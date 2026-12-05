import Foundation

/// 删了会怎样：给用户看的三档标签，比“安全等级”更直白
public enum Consequence: String, Sendable {
    /// 会自动重建：缓存、日志，程序下次用到会重新生成
    case rebuilt
    /// 要重新下载或重新生成：安装包、依赖、旧版本，需要时能再弄回来
    case redownload
    /// 找不回来：你的数据、作品、对话记录，清空废纸篓后就没了
    case lost
}

/// 规则的安全等级
public enum Safety: String, Sendable {
    /// 可放心清理：删掉后程序会自动重新生成
    case safe
    /// 需确认：通常可删，但可能有用户想保留的东西
    case review
    /// 只报告：不自动删，提示用户去对应 App 里自己处理
    case reportOnly
}

/// 一条规则如何找到要清理的项目
public enum Target: Sendable {
    /// 清理目录里的每一个子项（目录本身保留）。
    /// 路径里可以有 `*` 通配一层目录；excludingPrefixes 对通配到的目录名和子项名都生效
    case contents(of: String, excludingPrefixes: [String] = [])
    /// 清理这些路径本身（路径里同样可以有 `*`）
    case paths([String])
    /// 清理目录第一层里指定扩展名的文件
    case files(in: String, extensions: [String])
    /// 在这些目录下找 Chromium 内核（Chrome、Edge、Electron 应用等）的配置目录，
    /// 只清理其中的网页缓存，不碰书签、密码、Cookie 和网站数据。excluding 里的目录跳过
    case chromiumCaches(roots: [String], excluding: [String] = [])
    /// 已卸载 App 留下的数据（Application Support、Containers、Preferences 等）
    case leftovers
    /// 主目录里超过 minBytes 的单个文件（跳过 ~/Library、.git、node_modules 和 App 数据包）
    case largeFiles(minBytes: Int64)
    /// 超过 inactiveDays 天没改过的项目里，能重新安装/生成的依赖（node_modules、.venv 等）
    case projectDependencies(inactiveDays: Int)
    /// 超过 inactiveDays 天没改过的整个项目文件夹
    case staleProjects(inactiveDays: Int)
    /// Codex 的旧对话记录，按月份
    case codexSessions(olderThanDays: Int)
    /// 已经卸载的 AI 工具留下的文件夹
    case uninstalledTools([ToolTrace])
    /// 这些目录下按版本号命名的子文件夹，只保留最新版，其余是旧版本
    case olderVersions([String])
    /// 这些目录里指向已不存在文件的命令链接
    case brokenLinks([String])
    /// 主目录里 MacSweeper 不认识的隐藏文件夹（超过 minBytes 才列）：只列出来，不判断能不能删
    case unknownFolders(minBytes: Int64)
}

extension Target {
    /// 这条规则提到的固定路径（~ 开头或完整路径）。用来判断一个文件夹是不是“已经有规则管着”
    public var mentionedPaths: [String] {
        switch self {
        case let .contents(of: p, _): return [p]
        case let .paths(ps): return ps
        case let .files(in: d, _): return [d]
        case let .chromiumCaches(roots, _): return roots
        case let .olderVersions(dirs), let .brokenLinks(dirs): return dirs
        case let .uninstalledTools(traces): return traces.flatMap(\.paths)
        case .codexSessions: return [RuleBook.codexHome]
        case .leftovers, .largeFiles, .projectDependencies, .staleProjects, .unknownFolders: return []
        }
    }
}

extension Target {
    /// 会不会去读桌面、文稿、下载这几个文件夹。读的话 macOS 会弹窗问权限，所以简单模式不扫这些规则
    public var readsPersonalFolders: Bool {
        switch self {
        case .largeFiles, .projectDependencies, .staleProjects:
            return true   // 在整个主目录里找，包括桌面、文稿、下载
        case let .contents(of: path, _): return Self.isPersonal(path)
        case let .paths(paths): return paths.contains(where: Self.isPersonal)
        case let .files(in: dir, _): return Self.isPersonal(dir)
        case let .chromiumCaches(roots, _): return roots.contains(where: Self.isPersonal)
        case let .olderVersions(dirs), let .brokenLinks(dirs): return dirs.contains(where: Self.isPersonal)
        case .leftovers, .codexSessions, .uninstalledTools, .unknownFolders:
            return false   // “不认识”只看主目录第一层的隐藏文件夹，不进桌面、文稿、下载
        }
    }

    static let personalFolders = ["~/Desktop", "~/Documents", "~/Downloads"]

    static func isPersonal(_ path: String) -> Bool {
        let home = FileManager.default.homeDirectoryForCurrentUser.path
        let p = path.hasPrefix(home) ? "~" + path.dropFirst(home.count) : path
        return personalFolders.contains { p == $0 || p.hasPrefix($0 + "/") }
    }
}

/// 一个 AI 工具留在电脑上的痕迹：对应的 App 名字都没装时，这些路径才算残留
public struct ToolTrace: Sendable {
    public let name: String
    public let appNames: [String]
    public let paths: [String]

    public init(_ name: String, apps: [String], paths: [String]) {
        self.name = name
        self.appNames = apps
        self.paths = paths
    }
}

public struct Rule: Sendable, Identifiable {
    public let id: String
    public let name: String
    public let category: String
    public let safety: Safety
    public let detail: String
    public let target: Target
    /// 清理前必须先退出的 App（Bundle ID）；写成 "process:名字" 表示命令行程序
    public let quitApps: [String]

    /// 逐项检查所属 App 是否在运行，在运行的跳过
    public let skipsRunningApps: Bool
    /// 最近这么多天内改过的不算（比如刚做的备份可能还要用来回滚）
    public let minAgeDays: Int?
    /// 属于哪个 AI 工具（界面按工具分组）；nil 表示普通规则
    public let tool: String?
    /// 图标从哪个 App 读取（Bundle ID）。没装这个 App 时显示首字母
    public let iconBundleID: String?
    /// 删了会怎样
    public let consequence: Consequence

    /// “我们怎么知道的”：按查找方式自动生成的一句解释
    public var evidence: String {
        switch target {
        case let .contents(of: path, _): return L("在 %@ 里，这个位置是系统或 App 专门放这类文件的地方", short(path))
        case let .paths(paths): return L("按固定位置找到的：%@", paths.map(short).joined(separator: L("、")))
        case let .files(dir, exts): return L("在 %@ 里，按文件扩展名（%@）找到的", short(dir), exts.joined(separator: "/"))
        case .chromiumCaches: return L("浏览器引擎的缓存目录（Cache、Service Worker 缓存），只认这几个固定名字，不碰 Cookie、书签和网站数据")
        case .leftovers: return L("文件夹名是某个 App 的 ID，但电脑上已经没有这个 App，而且最近 30 天没改过")
        case .largeFiles: return L("主目录里超过 500MB 的单个文件，按大小找到的，和内容无关")
        case .projectDependencies: return L("项目文件夹里叫 node_modules、.venv 这类名字的目录，重新安装依赖就能恢复")
        case .staleProjects: return L("有 package.json、.git 等标记的项目文件夹，超过 60 天没改过")
        case .codexSessions: return L("Codex 按年月存放对话的目录，整月都早于两个月前")
        case .uninstalledTools: return L("工具的 App 已经不在“应用程序”里，这些是它固定会留下的文件夹")
        case .olderVersions: return L("同一个目录下按版本号命名的文件夹，只保留最新的")
        case .brokenLinks: return L("命令链接指向的文件已经不存在")
        case .unknownFolders: return L("超过 100MB，没有哪条规则管着它，名字也对不上电脑上装着的任何 App")
        }
    }

    private func short(_ path: String) -> String {
        path.replacingOccurrences(of: FileManager.default.homeDirectoryForCurrentUser.path, with: "~")
    }

    /// 简单模式只扫、只清这种：可放心清理、删了会自动重建、不用读桌面文稿下载
    public var runsInSimpleMode: Bool {
        safety == .safe && consequence == .rebuilt && !target.readsPersonalFolders
    }

    /// 没指定 quitApps 的浏览器类缓存，或者明确要求逐项检查的规则
    var checksOwnerPerItem: Bool {
        if case .chromiumCaches = target { return quitApps.isEmpty }
        return skipsRunningApps
    }

    public init(id: String, name: String, category: String, safety: Safety, detail: String,
                target: Target, quitApps: [String] = [], skipsRunningApps: Bool = false, minAgeDays: Int? = nil,
                tool: String? = nil, iconBundleID: String? = nil, consequence: Consequence? = nil) {
        // 没写的按安全等级推：可放心清理 → 会自动重建；需确认 → 要重新下载；只报告 → 找不回来
        self.consequence = consequence ?? (safety == .safe ? .rebuilt : safety == .review ? .redownload : .lost)
        self.id = id
        self.name = name
        self.category = category
        self.safety = safety
        self.detail = detail
        self.target = target
        self.quitApps = quitApps
        self.skipsRunningApps = skipsRunningApps
        self.minAgeDays = minAgeDays
        self.tool = tool
        self.iconBundleID = iconBundleID
    }
}

/// 所有路径都以 ~ 开头，相对于用户主目录
public enum RuleBook {
    static let wechat = "~/Library/Containers/com.tencent.xinWeChat/Data/Documents"
    static let chrome = "~/Library/Application Support/Google/Chrome"
    static let feishuContainer = "~/Library/Containers/com.bytedance.macos.feishu/Data"

    /// 内置规则 + 自定义规则。每次用到都重新读自定义规则文件，改完重新扫描就生效
    public static var all: [Rule] { builtIn + CustomRules.load().rules }
    /// “不认识”那一条规则的 ID。界面把它单独放一组，不和“不能删除”混在一起
    public static let unknownID = "unknown-folders"
    public static let builtIn: [Rule] = general + aiTools

    /// 苹果系统自带的缓存。大部分以 com.apple. 开头，下面这些不带前缀，但也是系统的：
    /// iCloud 同步（CloudKit）、定位（GeoServices）、家人共享（FamilyCircle）、钱包（PassKit）等后台服务一直在用，
    /// 它们运行时把文件夹移走可能让同步出小毛病，所以一律不碰
    public static let appleCacheNames = [
        "com.apple.", "Apple", "CloudKit", "GeoServices", "FamilyCircle", "familycircled", "PassKit",
        "Metadata", "SiriTTS", "storeassetd", "akd", "ColorSync", "TemporaryItems",
    ]

    static let general: [Rule] = [
        // MARK: 系统
        Rule(id: "user-caches", name: "应用缓存", category: "系统", safety: .safe,
             detail: "~/Library/Caches，各个 App 的缓存，删除后会自动重建（跳过苹果系统自带的缓存）",
             target: .contents(of: "~/Library/Caches", excludingPrefixes: appleCacheNames),
             skipsRunningApps: true),
        Rule(id: "sandbox-caches", name: "沙盒应用缓存", category: "系统", safety: .safe,
             detail: "从 App Store 安装的应用（飞书、腾讯会议等）各自的缓存目录",
             target: .contents(of: "~/Library/Containers/*/Data/Library/Caches",
                               excludingPrefixes: appleCacheNames),
             skipsRunningApps: true),
        Rule(id: "user-logs", name: "应用日志", category: "系统", safety: .safe,
             detail: "~/Library/Logs，各个 App 的运行日志",
             target: .contents(of: "~/Library/Logs", excludingPrefixes: ["MacSweeper"]),
             skipsRunningApps: true),
        Rule(id: "installers", name: "下载的安装包", category: "系统", safety: .review,
             detail: "~/Downloads 里的 .dmg / .pkg 安装包，软件装好后一般就没用了",
             target: .files(in: "~/Downloads", extensions: ["dmg", "pkg", "mpkg"])),
        Rule(id: "leftovers", name: "已卸载 App 的残留", category: "系统", safety: .review,
             detail: "找不到对应 App 的设置和数据文件夹，最近 30 天内有改动的不算。也可能属于命令行工具，请展开确认",
             target: .leftovers, consequence: .lost),

        Rule(id: "large-files", name: "大文件", category: "文件", safety: .review,
             detail: "主目录里超过 500MB 的单个文件，比如旧视频、安装镜像、虚拟机、压缩包。请展开逐个确认",
             target: .largeFiles(minBytes: 500_000_000), consequence: .lost),

        // MARK: 微信
        Rule(id: "wechat-browser", name: "微信内置浏览器缓存", category: "微信", safety: .safe,
             detail: "公众号文章、小程序网页的缓存，不影响聊天记录",
             target: .chromiumCaches(roots: ["\(wechat)/app_data/radium/web/profiles"]),
             quitApps: ["com.tencent.xinWeChat"]),
        Rule(id: "wechat-temp", name: "微信临时文件和日志", category: "微信", safety: .safe,
             detail: "微信的临时文件、运行日志和崩溃记录，不影响聊天记录",
             target: .paths(["\(wechat)/xwechat_files/*/temp", "\(wechat)/app_data/log",
                             "\(wechat)/app_data/crashinfo"]),
             quitApps: ["com.tencent.xinWeChat"]),
        Rule(id: "wechat-media-cache", name: "微信图片视频缓存", category: "微信", safety: .review,
             detail: "按月份存放的聊天图片、视频缓存。删除后，旧消息里的部分图片可能需要重新下载，或者已经过期看不了",
             target: .contents(of: "\(wechat)/xwechat_files/*/cache"),
             quitApps: ["com.tencent.xinWeChat"], consequence: .lost),

        // MARK: 飞书（两个版本：国内版 Lark.app 是沙盒 App，国际版 LarkSuite.app 不是）
        Rule(id: "feishu-browser", name: "飞书内置浏览器缓存", category: "飞书", safety: .safe,
             detail: "飞书文档、网页和小程序的缓存（在沙盒容器里，往往有几十 GB）。不影响聊天记录和文件",
             target: .chromiumCaches(roots: [feishuContainer + "/Library/Application Support/LarkShell/aha/users"]),
             quitApps: ["com.bytedance.macos.feishu"]),
        Rule(id: "larksuite-browser", name: "Lark 国际版内置浏览器缓存", category: "飞书", safety: .safe,
             detail: "LarkSuite 的文档和网页缓存，不影响聊天记录和文件",
             target: .chromiumCaches(roots: ["~/Library/Application Support/LarkInternational"]),
             quitApps: ["com.larksuite.larkApp"]),
        Rule(id: "feishu", name: "飞书数据（全部）", category: "大应用", safety: .reportOnly,
             detail: "包含上面的飞书缓存。其余是聊天记录和文件，请在 飞书 → 设置 → 通用 → 存储空间 里清理",
             target: .paths([feishuContainer, "~/Library/Application Support/LarkInternational"])),

        // MARK: 浏览器
        Rule(id: "chrome-cache", name: "Chrome 网页缓存", category: "浏览器", safety: .safe,
             detail: "网站的离线缓存和脚本缓存，不影响书签、密码和登录状态",
             target: .chromiumCaches(roots: [chrome]),
             quitApps: ["com.google.Chrome"]),
        Rule(id: "chromium-apps-cache", name: "其他浏览器和 Electron 应用缓存", category: "浏览器", safety: .review,
             detail: "Edge、夸克、豆包、飞书、VS Code 等的网页缓存。不影响登录状态，建议先退出这些应用",
             target: .chromiumCaches(roots: ["~/Library/Application Support"], excluding: [chrome])),

        // MARK: 开发
        Rule(id: "xcode-derived", name: "Xcode 编译缓存", category: "开发", safety: .safe,
             detail: "DerivedData，下次编译时会重新生成",
             target: .contents(of: "~/Library/Developer/Xcode/DerivedData")),
        Rule(id: "simulator-caches", name: "模拟器缓存", category: "开发", safety: .safe,
             detail: "CoreSimulator/Caches",
             target: .contents(of: "~/Library/Developer/CoreSimulator/Caches")),
        Rule(id: "xcode-device-support", name: "iOS 设备调试支持文件", category: "开发", safety: .review,
             detail: "连接旧 iPhone 调试时生成，再次连接会重新生成",
             target: .contents(of: "~/Library/Developer/Xcode/iOS DeviceSupport")),
        Rule(id: "npm-cache", name: "npm 缓存", category: "开发", safety: .safe,
             detail: "~/.npm/_cacache，下次安装依赖会重新下载",
             target: .paths(["~/.npm/_cacache"])),
        Rule(id: "cargo-cache", name: "Rust 依赖缓存", category: "开发", safety: .safe,
             detail: "~/.cargo/registry/cache",
             target: .paths(["~/.cargo/registry/cache"])),
        Rule(id: "gradle-cache", name: "Gradle 缓存", category: "开发", safety: .review,
             detail: "~/.gradle/caches，下次构建会重新下载",
             target: .paths(["~/.gradle/caches"])),
        Rule(id: "dot-cache", name: "~/.cache 通用缓存", category: "开发", safety: .review,
             detail: "命令行工具的缓存，可能包含下载好的 AI 模型等大文件，请先看清楚",
             target: .contents(of: "~/.cache")),

        // MARK: 不认识：只列出来，不提供删除
        Rule(id: unknownID, name: "不认识的文件夹", category: "不认识", safety: .reportOnly,
             detail: "主目录里的隐藏文件夹和“资料库”里的程序数据文件夹中，MacSweeper 认不出是哪个程序的那些，所以不会动。想知道能不能删，可以用“导出清单”或把名字拿去问 AI",
             target: .unknownFolders(minBytes: 100_000_000)),

        // MARK: 只报告，不自动删
        Rule(id: "wechat", name: "微信数据（全部）", category: "大应用", safety: .reportOnly,
             detail: "包含上面几项微信缓存。聊天记录和文件请在 微信 → 设置 → 通用 → 存储空间 里清理",
             target: .paths(["~/Library/Containers/com.tencent.xinWeChat"])),
        Rule(id: "chrome", name: "Chrome 数据（全部）", category: "大应用", safety: .reportOnly,
             detail: "包含上面的 Chrome 缓存。其余是书签、密码、网站数据，请在 Chrome → 设置 → 隐私 里管理",
             target: .paths([chrome])),
        Rule(id: "docker", name: "Docker 数据", category: "大应用", safety: .reportOnly,
             detail: "请在终端运行 docker system prune，或在 Docker Desktop 里清理",
             target: .paths(["~/Library/Containers/com.docker.docker"])),
        Rule(id: "ios-backups", name: "iPhone 备份", category: "大应用", safety: .reportOnly,
             detail: "请在 访达 → 你的 iPhone → 管理备份 里删除旧备份",
             target: .paths(["~/Library/Application Support/MobileSync/Backup"])),
        Rule(id: "trash", name: "废纸篓", category: "大应用", safety: .reportOnly,
             detail: "清空后无法恢复，请在程序坞里右键废纸篓自己清空",
             target: .paths(["~/.Trash"])),
    ]
}
