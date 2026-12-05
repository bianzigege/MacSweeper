import Foundation

/// 什么时候该提醒一句。只做判断，不发通知，方便自检
public enum Reminder {
    static let day: TimeInterval = 86_400
    /// 少于这么多就不值得打扰
    public static let worthBytes: Int64 = 1_000_000_000

    /// “好久没清理了”：上次检查是 7 天前、当时有 1GB 以上可以放心清理、7 天内没提醒过
    public static func cleanupDue(now: Date, lastScan: Date?, lastSafeBytes: Int64, lastReminded: Date?) -> Bool {
        guard let lastScan, now.timeIntervalSince(lastScan) >= 7 * day, lastSafeBytes >= worthBytes else { return false }
        return lastReminded.map { now.timeIntervalSince($0) >= 7 * day } ?? true
    }

    /// “废纸篓该清空了”：MacSweeper 移过去、还在废纸篓里的东西有 1GB 以上，最早的一批已经放了 3 天，7 天内没提醒过。
    /// 返回还占着多少；不该提醒时返回 nil
    public static func trashDue(now: Date, batches: [TrashBatch], lastReminded: Date?) -> Int64? {
        let waiting = batches.filter(\.isRestorable)
        guard let oldest = waiting.map(\.date).min(), now.timeIntervalSince(oldest) >= 3 * day else { return nil }
        let bytes = Undo.pendingTrashBytes(in: waiting)
        guard bytes >= worthBytes else { return nil }
        if let lastReminded, now.timeIntervalSince(lastReminded) < 7 * day { return nil }
        return bytes
    }
}
