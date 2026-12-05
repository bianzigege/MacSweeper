#!/usr/bin/env python3
"""英文翻译表：中文原文 → 英文。

改完运行 `python3 scripts/translations.py`，会：
1. 检查代码里用到的所有中文句子是否都有翻译（规则名称和说明由自检程序检查）
2. 检查每句的 %@、%ld 占位符中英文是否对得上
3. 生成 Resources/en.lproj/Localizable.strings
"""
import glob, json, os, re, sys

EN = {
    # —— 界面：状态和提示 ——
    "正在把上次清理的文件放回原处…": "Putting the last cleanup back…",
    "正在移到废纸篓…": "Moving to Trash…",
    "、": ", ",
    "正在退出 %@…": "Quitting %@…",
    "%@ 没有退出，可能在等你保存内容或确认。请切换过去处理一下，再点“重新扫描”。":
        "%@ didn't quit. It may be waiting for you to save or confirm something. Switch to it, then click “Rescan”.",
    "正在清理 %@…": "Cleaning %@…",
    "已将 %ld 个项目（%@）移到废纸篓": "Moved %ld items (%@) to the Trash",
    "有 %ld 个项目没能移动（通常是正在被使用），可以退出相关 App 后再试。":
        "%ld items couldn't be moved (usually because they're in use). Quit the related apps and try again.",
    "废纸篓里还有 %@，清空后空间才会真正释放": "%@ is still in the Trash. Empty it to actually free the space",
    "上次清理（%@）移走了 %ld 个项目，共 %@": "Last cleanup (%@) moved %ld items, %@ in total",
    "已把 %ld 个项目（%@）放回原处": "Put %ld items (%@) back where they were",
    "%ld 个原位置已经有新文件（App 重新生成了），留在废纸篓里没有覆盖。":
        "%ld items stayed in the Trash because their original locations already have new files (the app recreated them).",
    "%ld 个已经从废纸篓清空，找不回来了。": "%ld items were already emptied from the Trash and can't be recovered.",
    "重新打开 %@": "Reopen %@",
    "确认电脑一切正常后，清空废纸篓才会真正释放空间。": "Once everything works normally, empty the Trash to actually free the space.",
    "清理的文件还在废纸篓里，确认电脑正常后记得清空，空间才会真正释放":
        "Cleaned files are still in the Trash. Empty it once everything works normally to actually free the space",
    "这些 App 是 MacSweeper 帮你退出的，清理完可以重新打开": "MacSweeper quit these apps for you. Reopen them when you're done",
    "部分目录没有权限读取，授予“完全磁盘访问权限”后可以扫描得更完整":
        "Some folders can't be read. Grant “Full Disk Access” for a more complete scan",
    "打开废纸篓": "Open Trash",
    "撤销上次清理": "Undo Last Cleanup",
    "打开设置": "Open Settings",
    "可放心清理": "Safe to clean",
    "需确认": "Review first",
    "要先退出 App": "Quit app first",
    "%@正在运行": "%@ is running",
    "退出%@并清理": "Quit %@ and Clean",
    "退出%@": "Quit %@",
    "退出%@并清理“%@”？": "Quit %@ and clean “%@”?",
    "退出%@？": "Quit %@?",
    "退出并清理 %@": "Quit and Clean %@",
    "会像按 ⌘Q 一样让%@正常退出，然后把这一项移到废纸篓，完成后自动重新打开%@。":
        "%@ will quit normally, just like pressing ⌘Q. This item is then moved to the Trash, and %@ reopens automatically.",
    "会像按 ⌘Q 一样让%@正常退出。退出后这一项就能勾选了，挑好要删的再清理。":
        "%@ will quit normally, just like pressing ⌘Q. You can then select this item and choose what to delete.",
    "%@正在运行，退出后点“重新扫描”才能清理": "%@ is running. Quit it and click “Rescan” to clean this",
    "已跳过正在运行的：%@": "Skipped running apps: %@",
    "已选 %@": "%@ selected",
    "收起": "Show Less",
    "显示全部 %ld 项": "Show All %ld",
    "没有权限读取": "No permission to read",
    "取消": "Cancel",
    "查看明细": "Show details",
    "最后修改时间": "Last modified",
    "在访达中显示": "Show in Finder",
    "将 %ld 个项目（%@）移到废纸篓？": "Move %ld items (%@) to the Trash?",
    "把上次清理的 %ld 个项目放回原处？": "Put the %ld items from the last cleanup back?",
    "磁盘剩余空间：%@": "Free space: %@",
    "正在扫描（%ld/%ld）：%@": "Scanning (%ld/%ld): %@",
    "没有找到和“%@”有关的项目": "Nothing found for “%@”",
    "已选择 %@": "%@ selected",
    "%ld 个项目": "%ld items",
    "建议先退出相关 App。文件会进入废纸篓，确认电脑正常后再清空。":
        "Quitting related apps first is recommended. Files go to the Trash; empty it once everything works normally.",
    "会从废纸篓里把它们移回原来的位置。原位置已经有新文件的（比如 App 重新生成了缓存）不会覆盖。":
        "They'll be moved from the Trash back to where they were. Items whose original location already has new files (such as a regenerated cache) won't be overwritten.",
    "扫描一下，看看哪些空间可以腾出来": "Scan to see how much space you can free up",
    "只扫描、不删除。清理前会列出清单让你确认，文件只会移到废纸篓。":
        "Scanning never deletes anything. You'll review a list before cleaning, and files only go to the Trash.",
    "开始扫描": "Start Scan",
    "正在准备扫描…": "Preparing to scan…",
    "正在统计各应用的总占用（微信、Chrome 等），上面的可以先清理":
        "Tallying total usage per app (WeChat, Chrome, etc.). You can clean the items above meanwhile",
    "AI 工具与项目": "AI Tools & Projects",
    "自定义规则": "Custom Rules",
    "重新扫描": "Rescan",
    "自定义规则有问题，下面这些没有生效：": "Some custom rules have problems and weren't applied:",
    "移到废纸篓": "Move to Trash",
    "放回原处": "Put Back",
    "打开自定义规则文件": "Open Custom Rules File",
    "自定义规则：打开规则文件，改完保存后点“重新扫描”生效": "Custom rules: edit the rules file, save, then click “Rescan”",
    "搜索，如 微信": "Search, e.g. WeChat",
    "只报告，请在对应 App 里清理": "Report only: clean these inside each app",
    "展开（%ld 项）": "Expand (%ld)",
    "只报告": "Report only",

    # —— 自定义规则的提示 ——
    "自定义规则文件格式不对，整个文件没有生效：%@": "The custom rules file isn't valid, so none of it was applied: %@",
    "第 %ld 条“%@”：contents、paths、files 要写其中一个，而且只写一个":
        "Rule %ld “%@”: specify exactly one of contents, paths, or files",
    "第 %ld 条“%@”：safety 只能是 safe、review 或 reportOnly": "Rule %ld “%@”: safety must be safe, review, or reportOnly",
    "第 %ld 条“%@”：路径要以 ~/ 开头（只能清理你的主目录里的东西）：%@":
        "Rule %ld “%@”: paths must start with ~/ (only your home folder can be cleaned): %@",
    "缺少必填项 %@": "Missing required field %@",
    "“%@”的类型不对": "“%@” has the wrong type",
    "不是有效的 JSON（检查逗号、引号、括号）": "Not valid JSON (check commas, quotes, and brackets)",
    "你自己添加的规则": "A rule you added",
    "自定义": "Custom",

    # —— 核心模块生成的文字 ——
    "相关 App": "the related app",
    "命令行 %@": "Command-line %@",
    "%ld 年 %ld 月的对话（%ld 个）": "Conversations, %1$ld-%2$02ld (%3$ld)",
    "%@ 正在运行，请先退出": "%@ is running. Quit it first",
    "不在允许范围内": "Outside the allowed area",

    # —— 规则：分类 ——
    "系统": "System",
    "文件": "Files",
    "微信": "WeChat",
    "浏览器": "Browsers",
    "开发": "Development",
    "大应用": "Big apps",

    # —— 规则：系统 ——
    "应用缓存": "App caches",
    "~/Library/Caches，各个 App 的缓存，删除后会自动重建（跳过苹果系统自带的缓存）":
        "~/Library/Caches: each app's cache, rebuilt automatically after deletion (Apple's own caches are skipped)",
    "沙盒应用缓存": "Sandboxed app caches",
    "从 App Store 安装的应用（飞书、腾讯会议等）各自的缓存目录":
        "Cache folders of apps installed from the App Store (Lark, Tencent Meeting, etc.)",
    "应用日志": "App logs",
    "~/Library/Logs，各个 App 的运行日志": "~/Library/Logs: each app's log files",
    "下载的安装包": "Downloaded installers",
    "~/Downloads 里的 .dmg / .pkg 安装包，软件装好后一般就没用了":
        ".dmg / .pkg installers in ~/Downloads, usually unneeded once the app is installed",
    "已卸载 App 的残留": "Leftovers of uninstalled apps",
    "找不到对应 App 的设置和数据文件夹，最近 30 天内有改动的不算。也可能属于命令行工具，请展开确认":
        "Settings and data folders with no matching app; anything changed in the last 30 days is skipped. Some may belong to command-line tools, so expand and check",
    "大文件": "Large files",
    "主目录里超过 500MB 的单个文件，比如旧视频、安装镜像、虚拟机、压缩包。请展开逐个确认":
        "Single files over 500 MB in your home folder, such as old videos, disk images, VMs, and archives. Expand and review each one",

    # —— 规则：微信、浏览器 ——
    "微信内置浏览器缓存": "WeChat built-in browser cache",
    "公众号文章、小程序网页的缓存，不影响聊天记录": "Cache of official-account articles and mini-program pages. Chat history is not affected",
    "微信临时文件和日志": "WeChat temp files and logs",
    "微信的临时文件、运行日志和崩溃记录，不影响聊天记录": "WeChat temp files, logs, and crash reports. Chat history is not affected",
    "微信图片视频缓存": "WeChat image & video cache",
    "按月份存放的聊天图片、视频缓存。删除后，旧消息里的部分图片可能需要重新下载，或者已经过期看不了":
        "Chat image and video cache, by month. Afterwards, some images in old messages may need to be downloaded again or may have expired",
    "飞书": "Feishu",
    "飞书内置浏览器缓存": "Feishu built-in browser cache",
    "飞书文档、网页和小程序的缓存（在沙盒容器里，往往有几十 GB）。不影响聊天记录和文件":
        "Cache of Feishu docs, web pages and mini-programs (inside its sandbox, often tens of GB). Chats and files are not affected",
    "Lark 国际版内置浏览器缓存": "Lark (international) built-in browser cache",
    "LarkSuite 的文档和网页缓存，不影响聊天记录和文件": "Docs and web cache of LarkSuite. Chats and files are not affected",
    "飞书数据（全部）": "Feishu data (all)",
    "包含上面的飞书缓存。其余是聊天记录和文件，请在 飞书 → 设置 → 通用 → 存储空间 里清理":
        "Includes the Feishu caches above. The rest is chats and files; manage them in Feishu → Settings → General → Storage",
    "Chrome 网页缓存": "Chrome web cache",
    "网站的离线缓存和脚本缓存，不影响书签、密码和登录状态":
        "Offline and script caches of websites. Bookmarks, passwords, and sign-ins are not affected",
    "其他浏览器和 Electron 应用缓存": "Other browsers & Electron app caches",
    "Edge、夸克、豆包、飞书、VS Code 等的网页缓存。不影响登录状态，建议先退出这些应用":
        "Web caches of Edge, Quark, Doubao, Lark, VS Code, etc. Sign-ins are not affected; quitting these apps first is recommended",

    # —— 规则：开发 ——
    "Xcode 编译缓存": "Xcode build cache",
    "DerivedData，下次编译时会重新生成": "DerivedData, regenerated on the next build",
    "模拟器缓存": "Simulator caches",
    "iOS 设备调试支持文件": "iOS device support files",
    "连接旧 iPhone 调试时生成，再次连接会重新生成": "Created when debugging older iPhones; regenerated on the next connection",
    "npm 缓存": "npm cache",
    "~/.npm/_cacache，下次安装依赖会重新下载": "~/.npm/_cacache, re-downloaded the next time you install dependencies",
    "Rust 依赖缓存": "Rust dependency cache",
    "Gradle 缓存": "Gradle cache",
    "~/.gradle/caches，下次构建会重新下载": "~/.gradle/caches, re-downloaded on the next build",
    "~/.cache 通用缓存": "~/.cache general cache",
    "命令行工具的缓存，可能包含下载好的 AI 模型等大文件，请先看清楚":
        "Caches of command-line tools. May include large downloads such as AI models, so check first",

    # —— 规则：只报告 ——
    "微信数据（全部）": "WeChat data (all)",
    "包含上面几项微信缓存。聊天记录和文件请在 微信 → 设置 → 通用 → 存储空间 里清理":
        "Includes the WeChat caches above. Manage chat history and files in WeChat → Settings → General → Storage",
    "Chrome 数据（全部）": "Chrome data (all)",
    "包含上面的 Chrome 缓存。其余是书签、密码、网站数据，请在 Chrome → 设置 → 隐私 里管理":
        "Includes the Chrome cache above. The rest is bookmarks, passwords, and site data; manage them in Chrome → Settings → Privacy",
    "Docker 数据": "Docker data",
    "请在终端运行 docker system prune，或在 Docker Desktop 里清理": "Run docker system prune in Terminal, or clean up in Docker Desktop",
    "iPhone 备份": "iPhone backups",
    "请在 访达 → 你的 iPhone → 管理备份 里删除旧备份": "Delete old backups in Finder → your iPhone → Manage Backups",
    "废纸篓": "Trash",
    "清空后无法恢复，请在程序坞里右键废纸篓自己清空": "Emptying can't be undone. Right-click the Trash in the Dock and empty it yourself",

    # —— AI 工具：工具名 ——
    "通义千问": "Qwen",
    "元宝": "Yuanbao",
    "沉浸式翻译": "Immersive Translate",
    "AI 做的项目": "AI-made projects",
    "已卸载的 AI 工具": "Uninstalled AI tools",
    "命令行": "Command line",

    # —— AI 工具：Codex ——
    "修复留下的备份": "Backups left by repairs",
    "Codex 升级或修复数据时留下的旧备份文件，平时用不到。最近 7 天内的备份不算，可能还要用来回滚":
        "Old backups left when Codex upgraded or repaired its data; normally unused. Backups from the last 7 days are skipped in case you need to roll back",
    "插件目录缓存": "Plugin catalog cache",
    "插件市场、应用目录的缓存，Codex 下次打开会重新下载": "Caches of the plugin marketplace and app directory; Codex re-downloads them next time",
    "旧对话记录": "Old conversations",
    "两个月以前的对话，按月份列出。删除后，这些对话在 Codex 里就找不到、也不能接着聊了":
        "Conversations older than two months, by month. Once deleted, they can't be found or continued in Codex",
    "运行日志": "Logs",
    "运行日志数据库，不含对话内容。删除后 Codex 会重新生成": "Log database without conversation content. Codex recreates it",
    "生成的图片": "Generated images",
    "Codex 帮你生成的图片，按对话分文件夹。是你的作品，删除前先确认需要的已经另存":
        "Images Codex generated for you, one folder per conversation. They're your work, so save what you need first",
    "Codex 数据（全部）": "Codex data (all)",
    "包含上面几项。其余是对话索引数据库、插件和设置": "Includes the items above. The rest is the conversation index, plugins, and settings",

    # —— AI 工具：Claude ——
    "Claude Code 旧版本": "Old Claude Code versions",
    "Claude 桌面版自动更新后留下的旧版 Claude Code，只保留最新版；正在被使用的版本不会动":
        "Old Claude Code versions left after Claude desktop updates. Only the newest is kept; versions in use are never touched",
    "Cowork 虚拟机": "Cowork virtual machine",
    "Claude 桌面版 Cowork 功能用的虚拟机。不用 Cowork 可以删，以后再用会自动重新下载":
        "The VM used by Claude desktop's Cowork feature. Safe to delete if you don't use Cowork; it re-downloads when needed",
    "“应用程序”里的旧版备份": "Old app backups in Applications",
    "汉化补丁或升级时留下的 App 旧版副本。确认新版正常后，可以在“应用程序”里把它拖到废纸篓":
        "Old app copies left by localization patches or upgrades. Once the new version works, drag it to the Trash from Applications",
    "Claude 数据（全部）": "Claude data (all)",
    "包含上面几项。其余是网页缓存（Claude 运行时会跳过）、对话记录和设置":
        "Includes the items above. The rest is web cache (skipped while Claude runs), conversations, and settings",

    # —— AI 工具：ChatCut、WorkBuddy 等 ——
    "字体和组件缓存": "Font & component caches",
    "字体缓存、AI 助手组件的下载缓存和安装日志，会自动重新生成":
        "Font cache plus download caches and install logs of AI assistant components; regenerated automatically",
    "AI 助手工作文件夹": "AI assistant workspaces",
    "AI 剪辑助手处理每个项目时用的工作文件夹，可能有中间素材。对应项目做完了可以删":
        "Working folders the AI editing assistant uses per project; may contain intermediate media. Safe to delete once a project is done",
    "项目自动备份": "Project auto-backups",
    "剪辑项目的自动备份，按项目分文件夹。项目本身不受影响":
        "Automatic backups of editing projects, one folder per project. The projects themselves are not affected",
    "ChatCut 数据（全部）": "ChatCut data (all)",
    "包含上面几项。projects 里是你的剪辑项目，请在 ChatCut 里管理":
        "Includes the items above. projects holds your editing projects; manage them in ChatCut",
    "运行日志和追踪记录": "Logs and traces",
    "WorkBuddy 的运行日志和调试追踪记录": "WorkBuddy logs and debug traces",
    "WorkBuddy 数据（全部）": "WorkBuddy data (all)",
    "包含程序组件、插件和 ~/WorkBuddy 里的工作区（工作区里的项目在“AI 做的项目”里看）":
        "Includes components, plugins, and the workspaces in ~/WorkBuddy (see “AI-made projects” for the projects in them)",
    "通义千问数据（全部）": "Qwen data (all)",
    "缓存已包含在“沙盒应用缓存”里，其余是登录和设置": "Caches are already included in “Sandboxed app caches”; the rest is sign-in and settings",
    "元宝数据（全部）": "Yuanbao data (all)",
    "DeepSeek 数据（全部）": "DeepSeek data (all)",
    "数据很少，不需要清理": "Very little data; no cleanup needed",
    "Scriberr 数据（全部）": "Scriberr data (all)",
    "语音转文字的记录和模型，请在 Scriberr 里管理": "Transcription records and models; manage them in Scriberr",
    "沉浸式翻译数据（全部）": "Immersive Translate data (all)",
    "Cockpit Tools 数据（全部）": "Cockpit Tools data (all)",
    "DeskClaw 命令行工具（全部）": "DeskClaw command-line tools (all)",
    "你在终端里用的 claude、codex、openclaw 等命令都装在这里，不要删除":
        "The claude, codex, openclaw, and other commands you use in Terminal live here. Don't delete",

    # —— AI 工具：项目、已卸载工具、命令行 ——
    "长期没动的项目依赖": "Dependencies of inactive projects",
    "超过 30 天没改过的项目里的 node_modules、.venv 等。以后要接着做，在项目里重新安装依赖（如 npm install）就能恢复":
        "node_modules, .venv, etc. in projects untouched for 30+ days. To pick one up again, reinstall its dependencies (e.g. npm install)",
    "长期没动的项目": "Inactive projects",
    "超过 60 天没改过的项目文件夹，帮你梳理做完就没管的项目。确认不要了，点放大镜在访达里自己删除":
        "Project folders untouched for 60+ days, to help you find projects you finished and forgot. If you don't need one, click the magnifier and delete it in Finder",
    "已卸载 AI 工具的残留": "Leftovers of uninstalled AI tools",
    "App 已经删掉的 AI 工具留下的设置和数据。有的里面可能有工作文件（workspace），请展开先看看":
        "Settings and data left by AI tools whose apps were deleted. Some may contain work files (workspace), so expand and check first",
    "失效的命令链接": "Broken command links",
    "指向已删除 App 的命令（如 trae、codexbar），留着只会在终端里报错":
        "Commands pointing to deleted apps (e.g. trae, codexbar) that only cause errors in Terminal",
    "失效的命令链接（系统目录）": "Broken command links (system folders)",
    "在系统目录里，需要管理员权限。可以在终端运行 sudo rm 加上下面的路径来删除":
        "These are in system folders and need admin rights. To delete one, run sudo rm followed by its path in Terminal",
    # —— 卸载 App ——
    "清理垃圾": "Clean Up",
    "卸载 App": "Uninstall Apps",
    "卸载…": "Uninstall…",
    "卸载 %@": "Uninstall %@",
    "很久没用的 App：%ld 个，共 %@": "Apps not used in a long time: %ld, %@ in total",
    "超过 %ld 天没打开过，或者从没打开过": "Not opened in over %ld days, or never opened",
    "只看很久没用的": "Only unused",
    "搜索 App": "Search apps",
    "很久没用": "Unused",
    "从没打开过": "Never opened",
    "今天用过": "Used today",
    "%ld 天前用过": "Used %ld days ago",
    "系统自带": "Built-in",
    "MacSweeper 自己": "MacSweeper itself",
    "已保护": "Protected",
    "需要密码": "Needs password",
    "加入保护名单（不能卸载）": "Protect (prevent uninstalling)",
    "移出保护名单": "Remove Protection",
    "“%@”是苹果自带的 App，不能卸载": "“%@” is built into macOS and can't be uninstalled",
    "不能卸载 MacSweeper 自己": "MacSweeper can't uninstall itself",
    "“%@”在保护名单里。要卸载，先在右键菜单里把它移出保护名单":
        "“%@” is protected. To uninstall it, remove its protection from the right-click menu first",
    "只能卸载“应用程序”文件夹里的 App": "Only apps in the Applications folder can be uninstalled",
    "选中一个 App，按 ⌘⌫ 卸载；也可以把 App 拖进这个窗口": "Select an app and press ⌘⌫ to uninstall, or drag an app into this window",
    "打开确认清单（⌘⌫）。不会直接删除": "Opens the review list (⌘⌫). Nothing is deleted right away",
    "所有东西都只是移到废纸篓，可以撤销。勾选你要一起移走的文件。":
        "Everything only goes to the Trash and can be undone. Check the files you want to remove too.",
    "%@ 正在运行，要先退出才能卸载": "%@ is running. Quit it before uninstalling",
    "这个 App 是用 Homebrew 装的，建议在终端运行 brew uninstall --cask %@，不然 Homebrew 会以为它还装着":
        "This app was installed with Homebrew. Run brew uninstall --cask %@ in Terminal instead, or Homebrew will think it's still installed",
    "这些需要管理员权限，MacSweeper 不会动。卸载后如果不需要了，可以在终端运行 sudo rm 加上路径删除；不确定的话留着也没关系。":
        "These need admin rights, so MacSweeper won't touch them. If you no longer need them after uninstalling, run sudo rm followed by the path in Terminal; if unsure, leaving them is fine.",
    "将移走 %ld 项，共 %@": "%ld items will be removed, %@ in total",
    "这个 App 归系统所有，macOS 会弹出窗口要你输入电脑密码": "This app is owned by the system, so macOS will ask for your password",
    "你勾选了可能有你数据的项目（%@）": "You checked items that may contain your data (%@)",
    "我知道，一起移到废纸篓": "I Understand, Move to Trash",
    "里面可能有聊天记录、下载的文件、项目等。移到废纸篓后还能撤销，清空废纸篓后就找不回来了。":
        "They may contain chat history, downloads, projects, and more. You can still undo while they're in the Trash, but not after it's emptied.",
    "正在卸载 %@…": "Uninstalling %@…",
    "正在卸载 %@，请在弹出的窗口里输入电脑密码…": "Uninstalling %@. Enter your password in the window that appears…",
    "正在把 %@ 放回原处…": "Putting %@ back…",
    "%@ 没有退出，可能在等你保存内容或确认。请切换过去处理一下": "%@ didn't quit. It may be waiting for you to save or confirm something. Switch to it",
    "已卸载 %@：%ld 项（%@）移到了废纸篓": "Uninstalled %@: %ld items (%@) moved to the Trash",
    "后悔了可以撤销；确认没问题后清空废纸篓，空间才会真正释放。": "Changed your mind? Undo it. Once all is well, empty the Trash to actually free the space.",
    "撤销这次卸载": "Undo Uninstall",
    "已放回 %ld 项（%@）": "Put back %ld items (%@)",
    "已放回 %ld 项，%ld 项没能放回（可能需要电脑密码），请到废纸篓里手动拖回":
        "Put back %ld items; %ld couldn't be put back (a password may be needed). Drag them back from the Trash manually",
    "这个 App 受保护，不能卸载": "This app is protected and can't be uninstalled",
    "没能移到废纸篓": "Couldn't move to the Trash",
    "需要电脑密码，你取消了或者没有权限。可以在访达里把它拖到废纸篓": "A password was needed and was canceled or denied. You can drag it to the Trash in Finder",
    # 确认清单的分组和文件类型
    "一定会删 · App 本体": "Always removed · The app itself",
    "默认勾选 · ID 完全对得上的缓存和设置": "Checked · Caches and settings that exactly match the app",
    "默认勾选 · 开机自启项（会先停掉）": "Checked · Login items (stopped first)",
    "需要你确认 · 可能有你的数据": "Your call · May contain your data",
    "需要你确认 · 按名字找到的，不确定是不是它的": "Your call · Found by name, may not belong to it",
    "不会动 · 同一厂商其他 App 还在用": "Not touched · Still used by the developer's other apps",
    "不会动 · 系统级（需要管理员权限，见下方说明）": "Not touched · System level (needs admin rights, see below)",
    "App 本体": "The app itself",
    "缓存": "Cache",
    "设置": "Settings",
    "窗口状态": "Window state",
    "网络缓存": "Network cache",
    "网页缓存": "Web cache",
    "日志": "Logs",
    "脚本": "Scripts",
    "Cookie": "Cookies",
    "应用数据": "App data",
    "应用数据（沙盒）": "App data (sandbox)",
    "同一厂商其他 App 还在用的共享数据": "Shared data still used by the developer's other apps",
    "共享数据": "Shared data",
    "缓存（按名字找到的）": "Cache (found by name)",
    "日志（按名字找到的）": "Logs (found by name)",
    "名字相近，不确定是不是它的": "Similar name, may not belong to it",
    "开机自启项": "Login item",
    "系统级后台服务（需要管理员权限）": "System background service (needs admin rights)",
    "系统级辅助程序（需要管理员权限）": "System helper tool (needs admin rights)",
    # —— 重复文件 ——
    "重复文件": "Duplicates",
    "找出内容完全一样的文件": "Find files with exactly the same content",
    "查找桌面、文稿、下载、影片等文件夹里 1MB 以上的文件，逐字节比对内容。项目文件夹、App 的缓存和媒体库不会碰。":
        "Looks through Desktop, Documents, Downloads, Movies and more for files over 1 MB and compares their content byte by byte. Project folders, app caches and media libraries are left alone.",
    "开始查找": "Find Duplicates",
    "正在列出文件…": "Listing files…",
    "正在逐个比对内容…": "Comparing contents…",
    "完成": "Done",
    "%ld 组重复文件，每组只留一份能腾出 %@": "%ld groups of duplicates. Keeping one of each frees %@",
    "每组只留一份（推荐）": "Keep One of Each (Recommended)",
    "每组保留建议的那一份（优先保留不在“下载”里、名字不像副本的），其余勾上":
        "Keeps the suggested copy in each group (preferring ones outside Downloads whose names don't look like copies) and checks the rest",
    "全部取消": "Deselect All",
    "重新查找": "Search again",
    "%@ × %ld 份": "%@ × %ld copies",
    "克隆副本，删了不省空间": "Clones, no space saved",
    "这些文件在硬盘上共用同一份空间（比如在访达里按 ⌘D 复制出来的），删掉也腾不出空间":
        "These files share the same disk space (for example, copies made with ⌘D in Finder), so deleting them frees nothing",
    "可腾出 %@": "Frees %@",
    "建议保留": "Suggested to keep",
    "打开看看": "Open to check",
    "%ld 个文件": "%ld files",
    "没有找到重复文件": "No duplicates found",
    "每组至少要留一份，不能全部勾上": "Each group must keep at least one copy",
    "将 %ld 个重复文件移到废纸篓？": "Move %ld duplicate files to the Trash?",
    "每组都会留下至少一份。移走前会再核对一遍内容，后来改过的不会删。可以撤销。":
        "At least one copy of each is kept. Contents are checked again first, and anything changed since won't be removed. Undoable.",
    "已将 %ld 个重复文件移到废纸篓，腾出 %@": "Moved %ld duplicate files to the Trash, freeing %@",
    "撤销": "Undo",
    "和留下的那份内容已经不一样了，没有删": "No longer identical to the copy being kept, so it wasn't removed",
    "这一组没有留下任何一份，为了安全整组跳过": "No copy in this group would be kept, so the whole group was skipped for safety",

    # —— 撤销历史 ——
    "最近的清理记录，都可以撤销（文件还在废纸篓里）": "Recent cleanups, each can be undone (files are still in the Trash)",
    "%@ · %@ · %ld 项，%@": "%@ · %@ · %ld items, %@",
    "把“%@”移走的 %ld 个项目放回原处？": "Put back the %ld items removed by “%@”?",
    "正在把“%@”的文件放回原处…": "Putting back the files from “%@”…",

    # —— 菜单栏小工具、新版本提醒 ——
    "剩余 %@ / 共 %@": "%@ free of %@",
    "空间不多了，建议清理": "Running low on space, time to clean up",
    "上次扫描（%@）：可放心清理 %@": "Last scan (%@): %@ safe to clean",
    "打开 MacSweeper": "Open MacSweeper",
    "扫描一下": "Scan Now",
    "在菜单栏显示": "Show in Menu Bar",
    "退出 MacSweeper": "Quit MacSweeper",
    "硬盘空间不多了": "Disk space is running low",
    "只剩 %@。打开 MacSweeper 扫描一下，看看能腾出多少。": "Only %@ left. Open MacSweeper and scan to see how much you can free up.",
    "有新版本 %@（当前 %@）": "Version %@ is available (you have %@)",
    "去下载": "Download",

    # —— 说明卡：删了会怎样、我们怎么知道的 ——
    "这是什么": "What it is",
    "删了会怎样": "If removed",
    "我们怎么知道的": "How we know",
    "会自动重建": "Rebuilt automatically",
    "要重新下载": "Re-download needed",
    "找不回来": "Not recoverable",
    "会自动重建：这是缓存或日志，程序下次用到会重新生成，你不会察觉区别":
        "Rebuilt automatically: this is cache or logs; the app regenerates it next time and you won't notice a difference",
    "要重新下载或重新生成：以后需要时能再弄回来（重新下载、重新安装依赖、重新登录），但要花点时间":
        "Re-download or regenerate: you can get it back when needed (download again, reinstall dependencies, sign in again), but it takes time",
    "找不回来：这是你的数据或作品，移到废纸篓后还能撤销，清空废纸篓就没了。请逐项看清楚":
        "Not recoverable: this is your data or work. You can still undo while it's in the Trash, but once the Trash is emptied it's gone. Review each item",
    "属于 %@": "Belongs to %@",
    "需确认的项目要先展开看一眼，再整类勾选": "Expand and look first; then you can check the whole category",
    "这类删了找不回来，只能展开后逐项勾选": "These can't be recovered, so expand and check items one by one",
    "⚠️ 其中 %ld 项删了找不回来（清空废纸篓后就没了）：%@": "⚠️ %ld of these can't be recovered once the Trash is emptied: %@",
    "文件只会进入废纸篓，可以撤销；确认电脑正常后再清空废纸篓。": "Files only go to the Trash and can be undone; empty the Trash once everything works normally.",
    "在 %@ 里，这个位置是系统或 App 专门放这类文件的地方": "Inside %@, the place where the system or the app keeps exactly this kind of file",
    "按固定位置找到的：%@": "Found at a fixed location: %@",
    "在 %@ 里，按文件扩展名（%@）找到的": "Inside %@, found by file extension (%@)",
    "浏览器引擎的缓存目录（Cache、Service Worker 缓存），只认这几个固定名字，不碰 Cookie、书签和网站数据":
        "Browser-engine cache folders (Cache, Service Worker cache), only these fixed names; cookies, bookmarks and site data are never touched",
    "文件夹名是某个 App 的 ID，但电脑上已经没有这个 App，而且最近 30 天没改过":
        "The folder is named after an app's ID, but that app is no longer installed and nothing changed in the last 30 days",
    "主目录里超过 500MB 的单个文件，按大小找到的，和内容无关": "Single files over 500 MB in your home folder, found by size alone, regardless of content",
    "项目文件夹里叫 node_modules、.venv 这类名字的目录，重新安装依赖就能恢复":
        "Folders named node_modules, .venv and the like inside project folders; reinstalling dependencies brings them back",
    "有 package.json、.git 等标记的项目文件夹，超过 60 天没改过": "Project folders (with package.json, .git, etc.) untouched for over 60 days",
    "Codex 按年月存放对话的目录，整月都早于两个月前": "Codex's year/month conversation folders, where the whole month is older than two months",
    "工具的 App 已经不在“应用程序”里，这些是它固定会留下的文件夹": "The tool's app is no longer in Applications; these are the folders it always leaves behind",
    "同一个目录下按版本号命名的文件夹，只保留最新的": "Version-numbered folders in the same directory; only the newest is kept",
    "命令链接指向的文件已经不存在": "The command link points to a file that no longer exists",

    # —— 大文件明细、导出清单、安全说明 ——
    "视频": "Video", "图片": "Image", "音频": "Audio", "安装包/镜像": "Installer/image", "压缩包": "Archive",
    "虚拟机": "Virtual machine", "文档": "Document", "数据库": "Database", "其他": "Other",
    "从 %@ 下载的": "Downloaded from %@",
    "不是下载的，可能是你自己做的": "Not a download; probably something you made",
    "今天打开过": "Opened today",
    "最后打开：%ld 天前": "Last opened %ld days ago",
    "没有打开记录": "No record of being opened",
    "预览（看看里面是什么）": "Preview (see what's inside)",
    "导出清单": "Export List",
    "把勾选的项目存成一个文本文件放在桌面，可以发给懂的人或者问 AI 这些能不能删":
        "Saves the checked items as a text file on the Desktop, so you can send it to someone who knows or ask an AI whether they're safe to remove",
    "MacSweeper 清理清单": "MacSweeper cleanup list",
    "MacSweeper 清理清单 %@": "MacSweeper cleanup list %@",
    "以下是准备移到废纸篓的项目。标签含义：会自动重建 = 缓存日志；要重新下载 = 需要时能再弄回来；找不回来 = 你的数据或作品":
        "Items about to be moved to the Trash. Labels: rebuilt automatically = caches/logs; re-download needed = can be obtained again; not recoverable = your data or work",
    "这是什么：%@": "What it is: %@",
    "我们怎么知道的：%@": "How we know: %@",
    "合计 %ld 项，%@": "Total: %ld items, %@",
    "安全说明": "Safety",
    "安全说明：这个工具怎么保证不删错东西": "Safety: how this tool avoids removing the wrong things",
    "MacSweeper 怎么保证安全": "How MacSweeper keeps you safe",
    "关闭": "Close",
    "不放心的话，可以自己验证：": "Not convinced? Check for yourself:",
    "查看操作日志": "View Operation Log",
    "查看源代码（开源）": "View Source Code (open source)",
    "还可以用“导出清单”把要清理的东西存成文件，发给懂的人或者问 AI。":
        "You can also use “Export List” to save what's about to be cleaned and share it or ask an AI.",
    "只移到废纸篓，从不直接删除": "Only moves to the Trash, never deletes",
    "所有清理、卸载、重复文件处理，都是把文件移到废纸篓。想反悔就撤销，或者在废纸篓里拖回来。清空废纸篓这一步永远由你自己做":
        "Every cleanup, uninstall and duplicate removal moves files to the Trash. Changed your mind? Undo, or drag them back from the Trash. Emptying the Trash is always your own decision",
    "动手前一定先列清单": "Always shows the list first",
    "每一项都写明这是什么、删了会怎样（会自动重建 / 要重新下载 / 找不回来）、我们怎么知道的。找不回来的只能逐项勾":
        "Every item says what it is, what happens if removed (rebuilt / re-download / not recoverable) and how we know. Non-recoverable items can only be checked one by one",
    "每一次操作都能撤销": "Every action can be undone",
    "每次清理是一条记录，清理垃圾页面顶部列出来，可以单独撤销。原位置已经有新文件的不会覆盖":
        "Each cleanup is a record listed at the top of the Clean Up page and can be undone individually. Nothing is overwritten if a new file has appeared in the original place",
    "只碰你自己的主目录": "Only touches your own home folder",
    "桌面、文稿、下载等文件夹本身不会被动；系统文件、别的用户的东西碰不到。卸载 App 只限“应用程序”文件夹":
        "Desktop, Documents, Downloads and the like are never removed themselves; system files and other users' files are out of reach. Uninstalling is limited to the Applications folder",
    "所有操作都有日志": "Everything is logged",
    "每一次移动、撤销、拒绝都记在日志里，随时可以查": "Every move, undo and refusal is written to the log, which you can read any time",

    # —— 简单模式 ——
    "简单模式": "Simple Mode",
    "详细模式": "Detailed Mode",
    "硬盘剩余 %@": "%@ free on disk",
    "点一下，看看有多少可以放心清理的缓存": "Click to see how much cache can be safely cleaned",
    "开始检查": "Check Now",
    "正在检查…": "Checking…",
    "有 ": "",
    " 是缓存和日志": " of caches and logs",
    "删了会自动重建，不影响聊天记录、文件、登录状态。正在使用的 App 会自动跳过。":
        "They're rebuilt automatically and don't affect chats, files or sign-ins. Apps that are running are skipped.",
    "安全清理": "Safe Clean",
    "另有 %@ 属于正在运行的 App，等它们退出后再清": "Another %@ belongs to apps that are running; clean it after they quit",
    "很干净，没有可放心清理的缓存": "All clean, no cache to safely remove",
    "重新检查": "Check Again",
    "已清理 %@": "Cleaned %@",
    "文件在废纸篓里，用几天没问题再清空。后悔了可以撤销。": "The files are in the Trash; empty it after a few days if all is well. Changed your mind? Undo.",
    "还有 %@ 可以放心清理": "Another %@ can be safely cleaned",
    "再清理一次": "Clean Again",
    "把 %@ 的缓存移到废纸篓？": "Move %@ of cache to the Trash?",
    "这些都是缓存和日志，程序下次用到会自动重建。文件先进废纸篓，可以撤销。":
        "These are caches and logs that apps rebuild automatically. Files go to the Trash first and can be undone.",
    "简单模式只清理缓存和日志。想看明细、卸载 App、找重复文件，用详细模式。":
        "Simple mode only cleans caches and logs. For details, uninstalling apps or finding duplicates, use Detailed mode.",

    # —— 1.0：分享前的加固 ——
    "%@ 会先退出，清理完自动重新打开。只清缓存，聊天记录、文件和登录状态都不受影响。如果有没发出去的消息、没保存的内容，请先处理好。":
        "%@ will quit first and reopen after cleaning. Only caches are removed; chats, files and sign-ins are not affected. If you have unsent messages or unsaved work, take care of them first.",
    "**怎么出现的？**（在哪个页面、点了什么）": "**How did it happen?** (which page, what you clicked)",
    "**遇到了什么问题？**": "**What went wrong?**",
    "macOS 可能会问能不能访问桌面、文稿、下载。点“允许”就行；不允许也可以，那几个文件夹会跳过。":
        "macOS may ask for access to Desktop, Documents and Downloads. Click “Allow”; if you don't, those folders are skipped.",
    "☁️ 其中 %ld 个文件在 iCloud 里，移到废纸篓后，你所有设备上都会消失。":
        "☁️ %ld of these files are in iCloud. Moving them to the Trash removes them from all your devices.",
    "关掉它之后再检查": "Quit it, then check again",
    "反馈问题": "Report a Problem",
    "只检查缓存和日志，不看你的桌面、文稿和下载。macOS 可能会问能不能访问其他 App 的数据，这是为了找微信、飞书这些 App 里的缓存。点“允许”就行；不允许也没关系，那部分会跳过。":
        "Only caches and logs are checked; your Desktop, Documents and Downloads are not looked at. macOS may ask whether MacSweeper can access data from other apps. That's to find caches inside apps like WeChat and Feishu. Click “Allow”; if you don't, that part is simply skipped.",
    "在 iCloud 里：移到废纸篓后，你所有设备上都会消失": "In iCloud: moving it to the Trash removes it from all your devices",
    "正在清理 %@ 的缓存…": "Cleaning %@'s caches…",
    "每天检查一次有没有新版本": "Check for a new version once a day",
    "详细模式要找大文件和安装包，macOS 可能会问能不能访问桌面、文稿、下载。点“允许”就行；不允许也可以，那几项会跳过。":
        "To find large files and installers, macOS may ask for access to Desktop, Documents and Downloads. Click “Allow”; if you don't, those items are skipped.",
    "请不要贴出带你名字的文件路径或截图。": "Please don't paste file paths or screenshots that show your name.",
    "这些 App 开着，它们的缓存（共 %@）先没动：": "These apps are open, so their caches (%@ in total) were left alone:",
    "退出%@，清理 %@ 的缓存？": "Quit %@ and clean %@ of caches?",
    "退出并清理": "Quit and Clean",
    "不收集、不上传任何东西": "Nothing is collected or uploaded",
    "除了每天去 GitHub 查一次有没有新版本，不联网。你的文件、清单、使用情况都不会离开这台电脑。检查更新可以在下面关掉":
        "Apart from checking GitHub once a day for a new version, MacSweeper never goes online. Your files, lists and usage never leave this Mac. You can turn off update checks below",

    # —— 1.0.1：邮件反馈 ——
    "MacSweeper 反馈": "MacSweeper feedback",
    "遇到了什么问题？": "What went wrong?",
    "怎么出现的？（在哪个页面、点了什么）": "How did it happen? (which page, what you clicked)",
    "发邮件给作者": "Email the Author",
    "在 GitHub 上提（需要账号）": "Report on GitHub (account needed)",
    "复制邮箱地址：%@": "Copy Email Address: %@",
    "会自动带上版本号和系统版本，不带任何文件路径": "The app and macOS versions are filled in. No file paths are included",
    "MacSweeper %@ · 反馈邮箱：%@": "MacSweeper %@ · Feedback: %@",

    # —— 1.0.4：请访达代办 ——
    "%@ 没有卸载成功，App 还在“应用程序”里": "%@ was not uninstalled. The app is still in Applications",
    "你在密码框里点了取消，没有移走": "You cancelled the password prompt, so it was not moved",
    "它的 %ld 项相关文件（%@）已经移到废纸篓，可以撤销。": "%ld related items (%@) were moved to the Trash and can be undone.",
    "正在卸载 %@。访达会弹出窗口要你输入电脑密码；第一次还会问能不能让 MacSweeper 控制访达，点“好”":
        "Uninstalling %@. Finder will ask for your Mac password. The first time, macOS also asks whether MacSweeper may control Finder: click OK",
    "经访达": "via Finder",
    "访达没能移走它": "Finder could not move it",
    "访达没能移走它：%@": "Finder could not move it: %@",
    "需要允许 MacSweeper 控制访达：系统设置 → 隐私与安全性 → 自动化，打开 MacSweeper 下面的“访达”，再试一次":
        "Allow MacSweeper to control Finder: System Settings → Privacy & Security → Automation, turn on Finder under MacSweeper, then try again",

    # —— 1.0.5：做完说清楚、空间随时刷新 ——
    "MacSweeper 移到废纸篓的 %@ 还占着空间，确认电脑正常后清空废纸篓才会释放":
        "%@ moved to the Trash by MacSweeper still takes up space. Empty the Trash once everything works to free it",
    "已将 %ld 个重复文件（%@）移到废纸篓": "Moved %ld duplicate files (%@) to the Trash",
    "已移到废纸篓 %@": "Moved %@ to the Trash",
    "正在重新统计剩下的…": "Recounting what's left…",
    "用几天没问题再清空废纸篓。后悔了可以撤销。": "Empty the Trash after a few days if everything works. You can undo until then.",
    "硬盘现在剩 %@。": "%@ free on your disk now.",
    "硬盘现在剩 %@。废纸篓里还有 %@，清空废纸篓后约 %@。": "%@ free on your disk now. The Trash holds %@; after emptying it you'll have about %@.",
    "还有 %ld 项没能移走": "%ld more items could not be moved",

    # —— 1.0.6：提醒、按文件夹选 ——
    "%@（%ld 个，%@）": "%@ (%ld files, %@)",
    "%ld 天没清理了": "%ld days since your last cleanup",
    "上次检查时有 %@ 缓存可以放心清理。点这里打开 MacSweeper 看看现在有多少。": "Last time, %@ of cache was safe to clean. Click to open MacSweeper and see how much there is now.",
    "好久没清理、废纸篓该清空时提醒我（最多一周一次）": "Remind me to clean up or empty the Trash (at most once a week)",
    "废纸篓里还有 %@ 没清空": "%@ is still in the Trash",
    "把一个文件夹里的重复文件一次都勾上。别处没有另一份的，会自动留下一份": "Check all duplicates in one folder at once. If there is no other copy elsewhere, one is kept",
    "按文件夹选": "Select by Folder",
    "这些是 MacSweeper 前几天移过去的。电脑用着没问题的话，清空废纸篓，空间才会真正腾出来。": "MacSweeper moved these a few days ago. If your Mac works fine, empty the Trash to actually free the space.",

    # —— 1.1.0：红黄蓝分类、不认识、深度卸载 ——
    "不能删除": "Do Not Delete",
    "不能删除，请在对应 App 里清理": "Do not delete: manage these inside the app itself",
    "不认识，只列出来": "Unknown: listed only",
    "不认识的隐藏文件夹": "Hidden folders MacSweeper doesn't recognize",
    "不认识": "Unknown",
    "这些文件夹 MacSweeper 认不出是哪个程序的、里面是什么，所以不会动。想知道能不能删，可以用“导出清单”或把名字拿去问 AI":
        "MacSweeper can't tell which program these folders belong to or what's inside, so it leaves them alone. To find out whether they can be removed, use “Export list” or ask an AI about the name",
    "主目录里名字以点开头的隐藏文件夹，超过 100MB，而且不在 MacSweeper 认识的名单里":
        "A hidden folder in your home folder (name starts with a dot), over 100 MB, and not on MacSweeper's list of known folders",
    "可随时清理": "Clean Anytime",
    "需重点查看": "Review First",
    "正在使用，先别动": "In use: leave for now",
    "深度卸载：把它留下的相关文件全部勾上": "Deep uninstall: check everything it left behind",
    "已全部勾上，包括红色那组（可能有你的聊天记录、文件）。卸载后还会清掉它的隐私权限记录。和别的 App 共用的、系统级的仍然不动。":
        "Everything is checked, including the red group (which may hold your chats and files). Its privacy permissions are also reset after uninstalling. Files shared with other apps and system-level items are still left alone.",
    "现在只勾了确定属于它的缓存和设置。打开后会连它的数据一起移走。":
        "Only caches and settings that clearly belong to it are checked. Turn this on to remove its data too.",
    "需要你确认 · 可能有你的数据，删了找不回来": "Needs your confirmation · May contain your data, not recoverable",

    # —— 1.1.1 ——
    "不认识的文件夹": "Folders MacSweeper doesn't recognize",
    "主目录里的隐藏文件夹和“资料库”里的程序数据文件夹中，MacSweeper 认不出是哪个程序的那些，所以不会动。想知道能不能删，可以用“导出清单”或把名字拿去问 AI":
        "Hidden folders in your home folder and app data folders in Library that MacSweeper can't match to any program, so it leaves them alone. To find out whether they can be removed, use “Export list” or ask an AI about the name",
    "超过 100MB，没有哪条规则管着它，名字也对不上电脑上装着的任何 App": "Over 100 MB, not covered by any rule, and its name matches no app installed on this Mac",
    "这些在系统目录里，要管理员密码，MacSweeper 不会自己动。想删的话，点右边的放大镜在访达里找到它，拖进废纸篓并输入密码；不确定就留着，不影响使用。":
        "These are in system folders and need an administrator password, so MacSweeper won't touch them. To remove one, click the magnifier to find it in Finder, drag it to the Trash and enter your password. If unsure, leave it; it does no harm.",

    # —— 外观 ——
    "外观": "Appearance",
    "外观：跟随系统 / 浅色 / 深色": "Appearance: system / light / dark",
    "跟随系统": "System",
    "浅色": "Light",
    "深色": "Dark",

    # —— 空间地图 ——
    "空间地图": "Space Map",
    "看看空间都被谁占了": "See what's taking up your space",
    "扫描整个主目录，用色块显示每个文件夹、文件占多大。点色块可以一层层往里看。只看，不删。":
        "Scans your whole home folder and shows how big each folder and file is as blocks. Click a block to look inside. View only, nothing is deleted.",
    "已扫描 %ld 个文件，%@": "Scanned %ld files, %@",
    "整个主目录大约要半分钟": "The whole home folder takes about half a minute",
    "主目录": "Home",
    "其他小文件": "Other small files",
    "看看里面": "Look Inside",
    "点一下看看里面": "Click to look inside",
    "只看，不删。要清理请用“清理垃圾”“重复文件”，或者在访达里自己处理。":
        "View only. To clean up, use Clean Up or Duplicates, or handle it yourself in Finder.",

    # —— 拖进废纸篓的提醒、同 ID 副本 ——
    "%@ 已经从“应用程序”里移走了，这些是它留下的。勾选你要一起移到废纸篓的文件。":
        "%@ has been removed from Applications. These are the files it left behind; check the ones to move to the Trash too.",
    "%@ 没有留下需要清理的文件": "%@ didn't leave anything that needs cleaning",
    "App 进废纸篓时提醒清理残留": "Offer cleanup when an app is trashed",
    "你把 %@ 移到了废纸篓": "You moved %@ to the Trash",
    "你把 App 拖进废纸篓时，MacSweeper 会找出它留下的文件，提醒你要不要一起清理。需要 MacSweeper 开着（关掉窗口也行）":
        "When you drag an app to the Trash, MacSweeper finds the files it left behind and offers to clean them up. MacSweeper needs to be running (its window can be closed)",
    "它还留下 %ld 个相关文件（%@ 可以放心清理）。点这里看看要不要一起清理。":
        "It left %ld related files behind (%@ safe to clean). Click to review them.",
    "清理 %@ 留下的文件": "Clean Up What %@ Left Behind",
    "还装着另一份同样的 App（%@），缓存和设置是它在用的，所以只移走这一份 App，相关文件都不动":
        "Another copy of this app is installed (%@) and still uses its caches and settings, so only this copy is removed and its files are left alone",
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIT = r'"((?:[^"\\]|\\.)*)"'
UI_PATTERNS = [r'\bText\(' + LIT, r'\bLabel\(' + LIT, r'\bButton\(' + LIT, r'\.help\(' + LIT,
               r'\bTextField\(' + LIT, r'title: ' + LIT, r'summaryNumber\(' + LIT, r'case \.\w+: \(' + LIT]
CJK = re.compile(r'[\u4e00-\u9fff、]')


def used_keys():
    """代码里用到的界面文字（规则名称和说明由自检程序检查）"""
    keys = set()
    for f in glob.glob(os.path.join(ROOT, "Sources/MacSweeper/*.swift")) + \
             glob.glob(os.path.join(ROOT, "Sources/SweeperCore/*.swift")):
        s = open(f, encoding="utf-8").read()
        for m in re.finditer(r'\bL\(' + LIT, s):
            keys.add(m.group(1))
        if f.endswith("Uninstaller.swift") or f.endswith("UninstallView.swift"):
            # 分组标题、文件类型这些写在数组和元组里，按普通写法扫不到，这两个文件里的中文全部检查
            for m in re.finditer(LIT, s):
                if CJK.search(m.group(1)) and "\\(" not in m.group(1):
                    keys.add(m.group(1))
        if "/MacSweeper/" in f:
            for p in UI_PATTERNS:
                for m in re.finditer(p, s):
                    if "\\(" in m.group(1):
                        sys.exit(f"❌ {os.path.basename(f)} 里有没改成 L() 的带变量文字：{m.group(1)}")
                    keys.add(m.group(1))
    return {k for k in keys if CJK.search(k)}


def specifiers(s):
    """占位符类型，忽略位置编号（%1$ld 和 %ld 算同一种）"""
    return sorted(re.sub(r'\d+\$', '', m) .replace("02", "") for m in re.findall(r'%(?:\d+\$)?0?\d*(?:@|ld)', s))


def main():
    problems = []
    for k in sorted(used_keys() - EN.keys()):
        problems.append(f"缺少翻译：{k}")
    for zh, en in EN.items():
        if specifiers(zh) != specifiers(en):
            problems.append(f"占位符对不上：{zh} → {en}")
    if problems:
        print("\n".join("❌ " + p for p in problems))
        sys.exit(1)

    def esc(s):
        return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    out = os.path.join(ROOT, "Resources/en.lproj/Localizable.strings")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("/* 由 scripts/translations.py 生成，不要直接修改 */\n\n")
        for zh, en in EN.items():
            f.write(f'"{esc(zh)}" = "{esc(en)}";\n')
    # 访达右键菜单“服务”里的名字
    with open(os.path.join(ROOT, "Resources/en.lproj/ServicesMenu.strings"), "w", encoding="utf-8") as f:
        f.write('"用 MacSweeper 卸载" = "Uninstall with MacSweeper";\n')
    zh_out = os.path.join(ROOT, "Resources/zh-Hans.lproj/Localizable.strings")
    os.makedirs(os.path.dirname(zh_out), exist_ok=True)
    with open(zh_out, "w", encoding="utf-8") as f:
        f.write("/* 中文是原文，不需要翻译；这个文件让系统知道 App 支持中文 */\n")
    print(f"✅ {len(EN)} 句翻译，代码里用到的界面文字全部有翻译，占位符全部对得上")
    print(f"   已生成 {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
