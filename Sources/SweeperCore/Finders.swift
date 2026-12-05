import AppKit
import Foundation

// MARK: - 通配路径

enum PathPattern {
    /// 展开路径里的通配符：含 `*` 的那一段按文件名匹配（如 `*` 或 `*.backup-*`）。
    /// 隐藏文件只在模式本身以 . 开头时才匹配；名字以 skipPrefixes 开头的跳过
    static func expand(_ pattern: String, skipPrefixes: [String] = []) -> [URL] {
        let full = (pattern as NSString).expandingTildeInPath
        var matches = ["/"]
        for part in full.split(separator: "/").map(String.init) {
            if part.contains("*") {
                matches = matches.flatMap { dir -> [String] in
                    let names = (try? FileManager.default.contentsOfDirectory(atPath: dir)) ?? []
                    return names
                        .filter { part.hasPrefix(".") || !$0.hasPrefix(".") }
                        .filter { fnmatch(part, $0, 0) == 0 && !skipPrefixes.contains(where: $0.hasPrefix) }
                        .map { (dir as NSString).appendingPathComponent($0) }
                }
            } else {
                matches = matches.map { ($0 as NSString).appendingPathComponent(part) }
            }
        }
        return matches.map { URL(fileURLWithPath: $0) }
    }
}

// MARK: - Chromium 内核缓存

enum ChromiumCacheFinder {
    /// 这些子目录都是可重建的缓存；Cookie、Local Storage、IndexedDB、File System 等网站数据不碰
    static let cacheDirs = [
        "Cache", "Code Cache", "GPUCache", "DawnGraphiteCache", "DawnWebGPUCache", "GrShaderCache",
        "Service Worker/CacheStorage", "Service Worker/ScriptCache",
    ]

    /// 这些文件夹又大又不可能是浏览器配置（网站数据、程序依赖等），不进去找
    static let heavyDirs: Set<String> = [
        "node_modules", "vm_bundles", "IndexedDB", "File System", "blob_storage", "Local Storage",
        "Session Storage", "WebStorage", "databases", "Extensions", "shared_proto_db", "Sessions",
    ]

    /// 在 roots 下找 Chromium 配置目录（有 Preferences 文件的目录），返回其中的缓存目录
    static func find(roots: [String], excluding: [String]) -> [URL] {
        let excluded = Set(excluding.map { Scanner.expand($0).path })
        var found: [URL] = []
        for root in roots {
            walk(Scanner.expand(root), depth: 0, excluded: excluded, into: &found)
        }
        return found
    }

    private static func walk(_ dir: URL, depth: Int, excluded: Set<String>, into found: inout [URL]) {
        let fm = FileManager.default
        guard depth <= 5, !excluded.contains(dir.path) else { return }
        guard let names = try? fm.contentsOfDirectory(atPath: dir.path) else { return }

        if names.contains("Preferences") {
            for sub in cacheDirs {
                let url = dir.appendingPathComponent(sub)
                var isDir: ObjCBool = false
                if fm.fileExists(atPath: url.path, isDirectory: &isDir), isDir.boolValue {
                    found.append(url)
                }
            }
            // 配置目录里还可能嵌套别的配置目录（如 Codex/Default、Partitions/xxx），继续往下找，
            // 但下面 heavyDirs 里的网站数据文件夹不进去
        }
        let skip = Set(cacheDirs.map { String($0.split(separator: "/")[0]) })
        for name in names where !name.hasPrefix(".") && !skip.contains(name) && !heavyDirs.contains(name) {
            let url = dir.appendingPathComponent(name)
            let v = try? url.resourceValues(forKeys: [.isDirectoryKey, .isSymbolicLinkKey, .isPackageKey])
            if v?.isDirectory == true, v?.isSymbolicLink != true, v?.isPackage != true {
                walk(url, depth: depth + 1, excluded: excluded, into: &found)
            }
        }
    }
}

// MARK: - 大文件

enum LargeFileFinder {
    /// 这些目录不进去：删里面的文件会弄坏项目
    static let skipNames: Set<String> = ["node_modules"]
    /// 数据库文件通常是 App 的数据（聊天记录等），不列出
    static let skipExtensions: Set<String> = ["sqlite", "sqlite3", "db", "realm", "sqlite-wal", "db-wal"]

    static func find(minBytes: Int64) -> [URL] {
        let home = FileManager.default.homeDirectoryForCurrentUser
        let library = home.appendingPathComponent("Library").path
        let keys: [URLResourceKey] = [.isDirectoryKey, .isSymbolicLinkKey, .isPackageKey,
                                      .totalFileAllocatedSizeKey]
        guard let e = FileManager.default.enumerator(
            at: home, includingPropertiesForKeys: keys, options: [.skipsPackageDescendants],
            errorHandler: { _, _ in true })
        else { return [] }

        var found: [URL] = []
        while let url = e.nextObject() as? URL {
            guard let v = try? url.resourceValues(forKeys: Set(keys)) else { continue }
            // 隐藏文件和隐藏目录（.git、.codex 等）一般是程序数据，不碰
            let hidden = url.lastPathComponent.hasPrefix(".")
            if v.isDirectory == true {
                // App 数据包（如照片图库、.app）整体跳过；~/Library 由其他规则负责
                if hidden || url.path == library || skipNames.contains(url.lastPathComponent)
                    || v.isPackage == true {
                    e.skipDescendants()
                }
                continue
            }
            if hidden || v.isSymbolicLink == true { continue }
            if skipExtensions.contains(url.pathExtension.lowercased()) { continue }
            if Int64(v.totalFileAllocatedSize ?? 0) >= minBytes { found.append(url) }
        }
        return found
    }
}

// MARK: - 已卸载 App 的残留

enum LeftoverFinder {
    /// 去这些地方找以 Bundle ID 命名的文件夹/文件
    static let places = [
        "~/Library/Application Support", "~/Library/Containers", "~/Library/Group Containers",
        "~/Library/Preferences", "~/Library/Saved Application State", "~/Library/HTTPStorages",
        "~/Library/WebKit",
    ]

    /// 最近这么多天内有改动的，说明还在被使用，不算残留
    static let recentDays: Double = 30

    static func find(inventory: AppInventory.Snapshot? = nil) -> [URL] {
        let (installed, appNames) = inventory ?? AppInventory.scan()
        let cutoff = Date().addingTimeInterval(-recentDays * 86_400)
        let fm = FileManager.default
        var found: [URL] = []

        for place in places {
            let base = Scanner.expand(place)
            guard let names = try? fm.contentsOfDirectory(atPath: base.path) else { continue }
            let isGroup = place.hasSuffix("Group Containers")
            for name in names {
                guard let id = bundleID(fromName: name, isGroup: isGroup) else { continue }
                if isAppleOrSystem(id) || belongsToInstalled(id, installed, appNames) { continue }
                let url = base.appendingPathComponent(name)
                let modified = (try? url.resourceValues(forKeys: [.contentModificationDateKey]))?
                    .contentModificationDate ?? .distantFuture
                if modified < cutoff { found.append(url) }
            }
        }
        return found
    }

    /// 从文件名里取出 Bundle ID，取不出来就返回 nil（比如 "Google" 这种普通名字不处理，避免误删）
    static func bundleID(fromName name: String, isGroup: Bool) -> String? {
        var s = name
        for ext in [".plist", ".savedState", ".binarycookies"] where s.hasSuffix(ext) {
            s = String(s.dropLast(ext.count))
        }
        var parts = s.split(separator: ".").map(String.init)
        if isGroup {
            // 形如 "UBF8T346G9.com.foo.bar" 或 "group.com.foo.bar"
            if let first = parts.first, first.count == 10,
               first.allSatisfy({ $0.isUppercase || $0.isNumber }) { parts.removeFirst() }
            if parts.first == "group" { parts.removeFirst() }
        }
        guard parts.count >= 3, parts.allSatisfy({ !$0.isEmpty }),
              parts[0].first?.isLetter == true, parts[0].count <= 6,
              s.allSatisfy({ $0.isLetter || $0.isNumber || "._-".contains($0) })
        else { return nil }
        return parts.joined(separator: ".").lowercased()
    }

    static func isAppleOrSystem(_ id: String) -> Bool {
        ["com.apple.", "apple.", "systemgroup.", "com.microsoft.office", "com.microsoft.autoupdate"]
            .contains { id.hasPrefix($0) }
    }

    /// 保守判断，宁可漏掉一些残留，也不误删。满足任一条就算“还在用”：
    /// 1. 同一厂商（ID 前两段相同，如 com.docker）还有任何 App 或服务装着
    /// 2. ID 里某一段正好是某个已安装 App 的名字（如 com.electron.lark.xxx ↔ Lark.app）
    static func belongsToInstalled(_ id: String, _ installed: Set<String>, _ appNames: Set<String>) -> Bool {
        let parts = id.split(separator: ".").map(String.init)
        let vendor = parts.prefix(2).joined(separator: ".")
        if installed.contains(where: { $0 == vendor || $0.hasPrefix(vendor + ".") }) { return true }
        return parts.dropFirst().contains { $0.count >= 3 && appNames.contains($0) }
    }
}

/// 收集这台电脑上所有已安装 App（以及其中的辅助程序、扩展）和后台服务的 Bundle ID
public enum AppInventory {
    public typealias Snapshot = (ids: Set<String>, names: Set<String>)

    /// 返回（所有 Bundle ID，所有 App 名字），都转成小写。要 Spotlight 全盘查一次，一次扫描里只调用一次
    public static func scan() -> Snapshot {
        var apps = Set<String>()
        // 1. Spotlight 能找到的所有 App，不管装在哪里
        apps.formUnion(spotlightApps())
        // 2. 常见安装位置兜底（Spotlight 被关掉时）
        for dir in ["/Applications", "/Applications/Utilities", "/System/Applications",
                    "/System/Applications/Utilities", "~/Applications"] {
            let base = Scanner.expand(dir)
            let names = (try? FileManager.default.contentsOfDirectory(atPath: base.path)) ?? []
            for n in names where n.hasSuffix(".app") { apps.insert(base.appendingPathComponent(n).path) }
        }

        var ids = Set<String>()
        var names = Set<String>()
        for path in apps {
            let url = URL(fileURLWithPath: path)
            ids.formUnion(bundleIDs(inApp: url))
            names.insert(url.deletingPathExtension().lastPathComponent.lowercased())
        }
        // 3. 正在运行的程序
        for app in NSWorkspace.shared.runningApplications {
            if let id = app.bundleIdentifier { ids.insert(id.lowercased()) }
        }
        // 4. 后台服务（LaunchAgents / LaunchDaemons）的名字，命令行工具常用
        for dir in ["~/Library/LaunchAgents", "/Library/LaunchAgents", "/Library/LaunchDaemons"] {
            let files = (try? FileManager.default.contentsOfDirectory(atPath: Scanner.expand(dir).path)) ?? []
            for n in files where n.hasSuffix(".plist") { ids.insert(String(n.dropLast(6)).lowercased()) }
        }
        return (ids, names)
    }

    /// App 本身和里面的辅助程序、扩展、iOS App 外壳
    static func bundleIDs(inApp app: URL) -> Set<String> {
        var ids = Set<String>()
        if let id = AppCatalog.infoPlist(app)["CFBundleIdentifier"] as? String { ids.insert(id.lowercased()) }
        let fm = FileManager.default
        for sub in ["Contents/Library/LoginItems", "Contents/PlugIns", "Contents/XPCServices",
                    "Contents/Library/LaunchServices", "Contents/Helpers", "Contents/Frameworks",
                    "Contents/Extensions", "Wrapper"] {
            let dir = app.appendingPathComponent(sub)
            for n in (try? fm.contentsOfDirectory(atPath: dir.path)) ?? []
            where [".app", ".appex", ".xpc", ".systemextension"].contains(where: n.hasSuffix) {
                if let id = AppCatalog.infoPlist(dir.appendingPathComponent(n))["CFBundleIdentifier"] as? String {
                    ids.insert(id.lowercased())
                }
            }
        }
        return ids
    }

    static func spotlightApps() -> [String] {
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/bin/mdfind")
        p.arguments = ["kMDItemContentType == 'com.apple.application-bundle'"]
        let pipe = Pipe()
        p.standardOutput = pipe
        p.standardError = FileHandle.nullDevice
        guard (try? p.run()) != nil else { return [] }
        let data = pipe.fileHandleForReading.readDataToEndOfFile()
        p.waitUntilExit()
        return String(decoding: data, as: UTF8.self).split(separator: "\n").map(String.init)
    }
}

// MARK: - 不认识的隐藏文件夹

/// 主目录第一层、名字以点开头的文件夹里，MacSweeper 不认识的那些。
/// 认识 = 有规则管着，或者是常见的系统 / 开发工具文件夹。只负责“列出来”，从不建议删除
enum UnknownFinder {
    /// 常见的、一看就知道是什么的隐藏文件夹：系统的、命令行和开发工具的。它们不是垃圾，也不算“不认识”
    static let wellKnown: Set<String> = [
        ".Trash", ".ssh", ".gnupg", ".config", ".local", ".cache", ".cups", ".zsh_sessions", ".bash_sessions",
        ".npm", ".nvm", ".yarn", ".pnpm-store", ".bun", ".cargo", ".rustup", ".gradle", ".m2", ".docker", ".kube",
        ".vscode", ".cursor", ".swiftpm", ".cocoapods", ".gem", ".rbenv", ".pyenv", ".conda", ".ollama", ".android",
        ".oh-my-zsh", ".git", ".aws", ".azure", ".terraform.d", ".dotnet", ".nuget", ".deno", ".expo", ".ipython",
        ".jupyter", ".matplotlib", ".claude", ".codex",
    ]

    /// 已经有规则管着的隐藏文件夹名字（取每条规则路径里 ~/ 后面的第一段）
    static func ruleFolders(_ rules: [Rule]) -> Set<String> {
        let home = FileManager.default.homeDirectoryForCurrentUser.path
        var names = Set<String>()
        for path in rules.flatMap(\.target.mentionedPaths) {
            var p = path
            if p.hasPrefix(home + "/") { p = "~/" + p.dropFirst(home.count + 1) }
            guard p.hasPrefix("~/"), let first = p.dropFirst(2).split(separator: "/").first, first.hasPrefix(".") else { continue }
            names.insert(String(first))
        }
        return names
    }

    /// “资料库 / Application Support”里苹果系统自己的文件夹（名字不带 com.apple 的那些）
    static let appleSupport: Set<String> = [
        "addressbook", "callhistorydb", "callhistorytransactions", "clouddocs", "knowledge", "icloud", "mobilesync",
        "fileprovider", "crashreporter", "dock", "syncservices", "icdd", "networkserviceproxy", "diskimages", "animoji",
        "accessibility", "appstore", "contextstoreagent", "differentialprivacy", "facetime", "identityservices",
        "locationaccessstored", "notificationcenter", "quick look", "sharedfilelist", "siri", "tipsd", "transparencyd",
        "trustd", "videosubscriptionsd", "homeenergyd", "com.apple.sharedfilelist", "default", "controlcenter", "configurationprofiles",
        "automator", "script editor", "iphone simulator", "xcode", "developer", "garageband", "imovie", "logic", "final cut pro",
    ]

    /// “资料库 / Application Support”里认不出主人的文件夹：不是苹果的、没有规则管着、名字也对不上任何装着的 App
    static func findInAppSupport(_ dir: URL = Scanner.expand("~/Library/Application Support"), knownByRules: Set<String>,
                                 inventory: AppInventory.Snapshot) -> [URL] {
        let names = (try? FileManager.default.contentsOfDirectory(atPath: dir.path)) ?? []
        let idParts = Set(inventory.ids.flatMap { $0.split(separator: ".").map(String.init) }.filter { $0.count >= 3 })
        return names.filter { name in
            let n = name.lowercased()
            if name.hasPrefix(".") || n.hasPrefix("com.apple.") || appleSupport.contains(n) || knownByRules.contains(n) { return false }
            if inventory.ids.contains(n) || inventory.names.contains(n) || idParts.contains(n) { return false }
            // 名字是某个 App 的 ID 开头或带着它（com.foo.bar.helper ↔ com.foo.bar），或者和 App 名字互相包含（至少 4 个字）
            if inventory.ids.contains(where: { $0.hasPrefix(n + ".") || n.hasPrefix($0 + ".") }) { return false }
            if n.count >= 4, inventory.names.contains(where: { $0.count >= 4 && ($0.contains(n) || n.contains($0)) }) { return false }
            // 文件夹名是好几段的 ID（com.xxx.yyy）但对不上：归“已卸载 App 的残留”那条规则管，不重复列
            if LeftoverFinder.bundleID(fromName: name, isGroup: false) != nil { return false }
            return true
        }
        .map { dir.appendingPathComponent($0) }
        .filter { url in
            var isDir: ObjCBool = false
            return FileManager.default.fileExists(atPath: url.path, isDirectory: &isDir) && isDir.boolValue
        }
    }

    /// 规则里提到的“Application Support/<名字>”
    static func ruleSupportFolders(_ rules: [Rule]) -> Set<String> {
        var names = Set<String>()
        for path in rules.flatMap(\.target.mentionedPaths) {
            guard let r = path.range(of: "/Library/Application Support/"),
                  let first = path[r.upperBound...].split(separator: "/").first else { continue }
            names.insert(first.lowercased())
        }
        return names
    }

    /// 去掉点、横线、下划线、空格再比，“.qoder-cn” 才对得上 “Qoder CN”
    static func plain(_ s: String) -> String {
        s.lowercased().filter { !".-_ ".contains($0) }
    }

    /// 隐藏文件夹的名字对得上某个装着的 App（互相包含，至少 4 个字）
    static func matchesInstalledApp(_ folder: String, appNames: Set<String>) -> Bool {
        let n = plain(folder)
        guard n.count >= 4 else { return false }
        return appNames.contains { name in
            let a = plain(name)
            return a.count >= 4 && (a.contains(n) || n.contains(a))
        }
    }

    static func find(in home: URL = FileManager.default.homeDirectoryForCurrentUser, known: Set<String>,
                     appNames: Set<String> = []) -> [URL] {
        let names = (try? FileManager.default.contentsOfDirectory(atPath: home.path)) ?? []
        return names.filter { $0.hasPrefix(".") && !known.contains($0) && !wellKnown.contains($0)
                              && !matchesInstalledApp($0, appNames: appNames) }
            .map { home.appendingPathComponent($0) }
            .filter { url in
                var isDir: ObjCBool = false
                let v = try? url.resourceValues(forKeys: [.isSymbolicLinkKey])
                return FileManager.default.fileExists(atPath: url.path, isDirectory: &isDir) && isDir.boolValue && v?.isSymbolicLink != true
            }
    }
}
