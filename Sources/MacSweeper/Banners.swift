import AppKit
import SwiftUI
import SweeperCore

/// 结果列表顶部的几块：总览、清理/撤销结果、重新打开 App、权限提醒
extension ContentView {
    func reportBanner(_ report: CleanReport) -> some View {
        let batch = model.undoHistory.first { $0.id == report.batchID }
        return DoneCard(title: L("已将 %ld 个项目（%@）移到废纸篓", report.trashedCount, formatBytes(report.trashedBytes)),
                        failures: report.failures,
                        onUndo: batch.map { b in { model.undoCandidate = b; confirmingUndo = true } })
            .padding(.vertical, 6)
            .listRowSeparator(.hidden)
    }

    /// 顶部总览：能腾出多少、废纸篓还有多少、上次清理能不能撤销
    var summaryCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(alignment: .top, spacing: 0) {
                summaryNumber("可随时清理", model.safeBytes, Level.safe)
                summaryNumber("需重点查看", model.reviewBytes, Level.review)
                summaryNumber("正在使用，先别动", model.lockedBytes, Level.busy)
            }
            if model.trashInUse > 0 {
                HStack {
                    Label(L("废纸篓里还有 %@，清空后空间才会真正释放", formatBytes(model.trashInUse)), systemImage: "trash")
                        .font(.callout)
                    Spacer()
                    Button("打开废纸篓") {
                        NSWorkspace.shared.open(FileManager.default.homeDirectoryForCurrentUser
                            .appendingPathComponent(".Trash"))
                    }
                }
            }
            if !model.undoHistory.isEmpty {
                VStack(alignment: .leading, spacing: 6) {
                    Label("最近的清理记录，都可以撤销（文件还在废纸篓里）", systemImage: "clock.arrow.circlepath")
                        .font(.callout.weight(.medium))
                    ForEach(model.undoHistory.prefix(5)) { batch in
                        HStack {
                            Text(L("%@ · %@ · %ld 项，%@", batch.date.formatted(.dateTime.month().day().hour().minute()),
                                   batch.title, batch.moves.count, formatBytes(batch.bytes)))
                                .font(.callout).foregroundStyle(.secondary)
                            Spacer()
                            Button("撤销") { model.undoCandidate = batch; confirmingUndo = true }
                                .controlSize(.small)
                        }
                    }
                }
            }
        }
        .padding(14)
        .background(.quaternary.opacity(0.35), in: RoundedRectangle(cornerRadius: 10))
        .listRowSeparator(.hidden)
        .padding(.vertical, 6)
    }

    func summaryNumber(_ title: String, _ bytes: Int64, _ color: Color) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(formatBytes(bytes)).font(.title2.weight(.semibold)).monospacedDigit().foregroundStyle(color)
            Text(L(title)).font(.caption).foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    func undoBanner(_ r: UndoReport) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Label(L("已把 %ld 个项目（%@）放回原处", r.restoredCount, formatBytes(r.restoredBytes)),
                  systemImage: "arrow.uturn.backward.circle.fill")
                .font(.headline).foregroundStyle(Brand.blue)
            if r.occupiedCount > 0 {
                Text(L("%ld 个原位置已经有新文件（App 重新生成了），留在废纸篓里没有覆盖。", r.occupiedCount))
                    .font(.callout).foregroundStyle(.secondary)
            }
            if r.goneCount > 0 {
                Text(L("%ld 个已经从废纸篓清空，找不回来了。", r.goneCount)).font(.callout).foregroundStyle(Level.review)
            }
        }
        .padding(.vertical, 6)
    }

    /// 只退出、还没重新打开的 App
    var reopenBanner: some View {
        HStack {
            Label("这些 App 是 MacSweeper 帮你退出的，清理完可以重新打开", systemImage: "arrow.uturn.backward.circle")
                .font(.callout)
            Spacer()
            ForEach(model.appsToReopen, id: \.self) { url in
                Button(L("重新打开 %@", FileManager.default.displayName(atPath: url.path))) { model.reopen([url]) }
            }
        }
        .padding(.vertical, 6)
    }

    var permissionBanner: some View {
        HStack {
            Label("部分目录没有权限读取，授予“完全磁盘访问权限”后可以扫描得更完整",
                  systemImage: "lock.fill")
                .font(.callout)
            Spacer()
            Button("打开设置") {
                NSWorkspace.shared.open(URL(string:
                    "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles")!)
            }
        }
        .padding(.vertical, 6)
    }

    // MARK: 底部
}
