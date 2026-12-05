import AppKit
import SwiftUI
import SweeperCore
import UserNotifications

/// 菜单栏小工具的数据：剩余空间（每分钟刷新）、上次扫描能腾出多少、空间不足提醒
@MainActor
final class MenuBarModel: ObservableObject {
    @Published var freeBytes: Int64 = 0
    @Published var totalBytes: Int64 = 0
    private var timer: Timer?

    static let showKey = "showMenuBar"
    static let lastSafeKey = "lastScanSafeBytes"
    static let lastScanDateKey = "lastScanDate"
    static let lastWarnKey = "lastLowSpaceWarning"
    /// 定期提醒的开关（安全说明页里可以关）和上次提醒的时间
    static let remindKey = "reminders"
    static let lastCleanupRemindKey = "lastCleanupReminder"
    static let lastTrashRemindKey = "lastTrashReminder"
    /// 低于这个就算空间不足：10GB 或 10%
    static let lowBytes: Int64 = 10_000_000_000
    static let lowRatio = 0.10

    init() {
        refresh()
        timer = Timer.scheduledTimer(withTimeInterval: 60, repeats: true) { [weak self] _ in
            Task { @MainActor in self?.refresh() }
        }
    }

    var isLow: Bool {
        totalBytes > 0 && (freeBytes < Self.lowBytes || Double(freeBytes) / Double(totalBytes) < Self.lowRatio)
    }

    /// 上次扫描“可放心清理”多少（扫描时由 SweepModel 记下来）
    var lastSafeBytes: Int64 { Int64(UserDefaults.standard.integer(forKey: Self.lastSafeKey)) }
    var lastScanDate: Date? { UserDefaults.standard.object(forKey: Self.lastScanDateKey) as? Date }

    func refresh() {
        let home = FileManager.default.homeDirectoryForCurrentUser
        let v = try? home.resourceValues(forKeys: [.volumeAvailableCapacityForImportantUsageKey, .volumeTotalCapacityKey])
        freeBytes = v?.volumeAvailableCapacityForImportantUsage ?? 0
        totalBytes = Int64(v?.volumeTotalCapacity ?? 0)
        if isLow { warnIfNeeded() }
        remindIfDue()
    }

    /// 两种温和的提醒，各自最多一周一次：好久没清理了；移到废纸篓的东西放了几天还没清空。
    /// 只提醒，不替你做任何事
    private func remindIfDue() {
        let d = UserDefaults.standard
        guard d.object(forKey: Self.remindKey) as? Bool ?? true else { return }
        let now = Date()
        if Reminder.cleanupDue(now: now, lastScan: lastScanDate, lastSafeBytes: lastSafeBytes,
                               lastReminded: d.object(forKey: Self.lastCleanupRemindKey) as? Date) {
            d.set(now, forKey: Self.lastCleanupRemindKey)
            let days = Int(now.timeIntervalSince(lastScanDate ?? now) / 86_400)
            notify(id: "cleanup-due", title: L("%ld 天没清理了", days),
                   body: L("上次检查时有 %@ 缓存可以放心清理。点这里打开 MacSweeper 看看现在有多少。", formatBytes(lastSafeBytes)))
            return
        }
        Task {
            let last = d.object(forKey: Self.lastTrashRemindKey) as? Date
            let bytes = await Task.detached(priority: .utility) { Reminder.trashDue(now: now, batches: Undo.history(), lastReminded: last) }.value
            guard let bytes else { return }
            d.set(now, forKey: Self.lastTrashRemindKey)
            notify(id: "trash-due", title: L("废纸篓里还有 %@ 没清空", formatBytes(bytes)),
                   body: L("这些是 MacSweeper 前几天移过去的。电脑用着没问题的话，清空废纸篓，空间才会真正腾出来。"))
        }
    }

    private func notify(id: String, title: String, body: String) {
        let content = UNMutableNotificationContent()
        content.title = title
        content.body = body
        let center = UNUserNotificationCenter.current()
        center.requestAuthorization(options: [.alert, .sound]) { granted, _ in
            guard granted else { return }
            center.add(UNNotificationRequest(identifier: id, content: content, trigger: nil))
        }
    }

    /// 空间不足时提醒一次，一天最多一次
    private func warnIfNeeded() {
        let last = UserDefaults.standard.object(forKey: Self.lastWarnKey) as? Date ?? .distantPast
        guard Date().timeIntervalSince(last) > 86_400 else { return }
        UserDefaults.standard.set(Date(), forKey: Self.lastWarnKey)
        let content = UNMutableNotificationContent()
        content.title = L("硬盘空间不多了")
        content.body = L("只剩 %@。打开 MacSweeper 扫描一下，看看能腾出多少。", formatBytes(freeBytes))
        let center = UNUserNotificationCenter.current()
        center.requestAuthorization(options: [.alert, .sound]) { granted, _ in
            guard granted else { return }
            center.add(UNNotificationRequest(identifier: "low-space", content: content, trigger: nil))
        }
    }

    /// 菜单栏上显示的短文字，比如“91 GB”
    var label: String {
        let f = ByteCountFormatter()
        f.countStyle = .file
        f.allowedUnits = [.useGB, .useTB]
        f.allowsNonnumericFormatting = false
        return f.string(fromByteCount: freeBytes)
    }
}

/// 菜单栏里的菜单内容
struct MenuBarMenu: View {
    @EnvironmentObject var menu: MenuBarModel
    @Environment(\.openWindow) private var openWindow
    @AppStorage(MenuBarModel.showKey) private var show = true

    var body: some View {
        Text(L("剩余 %@ / 共 %@", formatBytes(menu.freeBytes), formatBytes(menu.totalBytes)))
        if menu.isLow { Text(L("空间不多了，建议清理")) }
        if menu.lastSafeBytes > 0, let date = menu.lastScanDate {
            Text(L("上次扫描（%@）：可放心清理 %@", date.formatted(.dateTime.month().day().hour().minute()),
                   formatBytes(menu.lastSafeBytes)))
        }
        Divider()
        Button(L("打开 MacSweeper")) { open() }
        Button(L("扫描一下")) {
            open()
            NotificationCenter.default.post(name: .scanRequested, object: nil)
        }
        Divider()
        Toggle(L("在菜单栏显示"), isOn: $show)
        Button(L("退出 MacSweeper")) { NSApp.terminate(nil) }
    }

    private func open() {
        NSApp.setActivationPolicy(.regular)
        openWindow(id: "main")
        NSApp.activate(ignoringOtherApps: true)
    }
}

extension Notification.Name {
    static let scanRequested = Notification.Name("MacSweeperScanRequested")
}
