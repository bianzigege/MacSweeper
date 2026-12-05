<p align="center">
  <img src="Resources/AppIcon.png" width="128" alt="MacSweeper 图标">
</p>

<h1 align="center">MacSweeper</h1>

<p align="center">安全、透明、免费的 Mac 垃圾清理工具 · 原生 SwiftUI · 只移到废纸篓，从不直接删除</p>

<p align="center">中文 · <a href="README.en.md">English</a></p>

<p align="center"><img src="docs/宣传配图/1-简单模式.png" width="720" alt="简单模式：一个数字，一个按钮"></p>

## 三句话

1. 打开就是**简单模式**：一个数字（有多少缓存可以放心清理），一个按钮（安全清理）。只碰删了会自动重建的缓存和日志，不看你的桌面、文稿和下载，聊天记录、文件、登录状态一概不碰。开着的 App（比如微信）会按大小列出来，可以一键“退出并清理”，清理完自动重新打开。
2. 所有东西都只是**移到废纸篓**，可以一键撤销。清空废纸篓这一步永远由你自己做。除了每天查一次新版本（可以关掉），**不联网、不收集、不上传任何东西**。
3. 想看明细、卸载 App、找重复文件、看空间地图，切到**详细模式**，每一项都写明这是什么、删了会怎样、我们怎么知道的。

## 详细模式有什么

<p align="center"><img src="docs/宣传配图/3-详细模式.png" width="720" alt="详细模式：每一项都有说明卡"></p>

- **清理缓存和日志**：应用缓存、沙盒应用缓存、日志、npm / Rust / Gradle / Xcode 等开发缓存
- **国内应用专项**：微信内置浏览器缓存（往往有几十 GB）、微信临时文件、飞书等
- **浏览器缓存**：Chrome、Edge 及各种 Electron 应用的 Service Worker 缓存，不碰书签、密码和登录状态
- **已卸载 App 的残留**：保守识别，宁可漏掉也不误删
- **大文件查找**：列出主目录里超过 500MB 的文件，逐个决定；在 iCloud 里的会单独提醒“所有设备都会删除”
- **AI 工具与项目**：按工具分组、显示各自的图标——Codex、Claude、ChatCut、WorkBuddy、通义千问、元宝、DeepSeek 等每个工具占了多少、哪些能清；长期没动的项目和它们的依赖（node_modules、.venv 等）；已卸载 AI 工具（Trae、Cursor、豆包等）的残留；失效的命令链接
- **图标不打包进项目**：各 AI 工具的图标在运行时从你电脑上已安装的 App 里读取，仓库里不存放任何其他公司的 logo
- **逐项勾选**：每一类都能展开，看清楚每个文件夹的大小和修改时间再决定
- **App 正在运行时自动跳过**它的文件；也可以一键“退出 App 并清理”，清理完自动重新打开
- **卸载 App**：列出很久没用的 App；选中后按 ⌘⌫（或右键、或把 App 拖进窗口/程序坞图标）打开确认清单，App 和它的缓存、设置、开机自启项一起移到废纸篓，可以撤销
- **重复文件**：逐字节比对内容找出重复文件，识别 APFS 克隆副本（删了不省空间），跳过项目文件夹和 App 数据；默认不勾，每组至少留一份
- **空间地图**：用色块显示主目录里每个文件夹、文件占多大，点进去一层层看（只看不删）
- **飞书清理**：飞书、Lark 国际版的内置浏览器缓存（沙盒容器里，往往几十 GB），聊天记录和文件只报告
- **菜单栏小工具**：屏幕顶部显示剩余空间，空间不足时变橙色并提醒；点开可以直接扫描
- **新版本提醒**：每天查一次 GitHub，有新版本在界面顶部提示，点“去下载”打开下载页；在“安全说明”里可以关掉
- **撤销上次清理**：一键把上次移到废纸篓的文件放回原处（App 重开后也能撤销）
- **顶部总览**：能腾出多少、废纸篓里还有多少没清空；支持搜索和折叠分组
- **自定义规则**：不用改代码，在规则文件里加自己的清理项
- **中英文界面**：跟随系统语言

## 下载安装

到 [Releases](../../releases) 下载最新的 `MacSweeper-x.y.z.dmg`，打开后把 MacSweeper 拖进“应用程序”。支持 macOS 13 及以上，Apple 芯片和 Intel 芯片都可以。

> 目前没有苹果开发者签名，第一次打开会被 macOS 拦下。放行方法：
> 1. 先双击 MacSweeper，看到提示后点“完成”；
> 2. 打开“系统设置 → 隐私与安全性”，拉到最下面，点 MacSweeper 旁边的**“仍要打开”**，输入开机密码确认；
> 3. 之后就能正常双击使用了。（macOS 14 及更早的系统，也可以直接右键 MacSweeper → 打开。）

第一次检查时，macOS 可能会问“MacSweeper 想访问其他 App 的数据”，这是为了找微信、飞书这些 App 里的缓存；在详细模式里找大文件时，还可能问能不能访问桌面、文稿、下载。点“允许”就行，不允许也可以，那几项会跳过。简单模式不会碰桌面、文稿和下载。

想核对下载的安装包有没有被改过：每个版本的发布页都附了 SHA-256 校验码，在终端里运行 `shasum -a 256 MacSweeper-x.y.z.dmg`，看结果是否一致。

## 遇到问题

点 App 里的**“反馈问题”**（简单模式右下角，或“安全说明”页），可以选：
- **发邮件给作者**：不需要 GitHub 账号，会打开“邮件”App，主题和版本号都填好了
- **在 GitHub 上提**：需要 GitHub 账号，也可以直接在 [Issues](../../issues) 里提

也可以直接写信到 **[bianzigege2026@gmail.com](mailto:bianzigege2026@gmail.com)**。反馈里只带 App 版本和系统版本，不带任何文件路径；截图前请挡住带你名字的地方。

## 从源码编译

只需要 Xcode 命令行工具（`xcode-select --install`），不需要完整的 Xcode。

### 图形界面（推荐）

```bash
./scripts/build-app.sh
```

生成 `build/MacSweeper.app`，双击就能打开，也可以拖到“应用程序”文件夹。

图标由 `scripts/make-icon.swift` 用代码绘制：蓝底 + 白色废纸篓，篓身上镂空一个“撤销”箭头，意思是“只进废纸篓，可以撤销”。品牌只用蓝和白两种颜色。想改颜色或造型就改这个文件，再运行 `swift scripts/make-icon.swift` 重新生成。

界面流程：开始扫描 → 勾选要清理的类别 → 移到废纸篓 → 确认。

点类别右边的 `>` 可以展开明细，逐个勾选或取消具体项目（会显示最后修改时间），点放大镜能在访达里定位。类别前的勾选框是三态的：全选 / 部分选（−）/ 未选。

### 打包发给别人

```bash
./scripts/make-dmg.sh
```

生成 `build/MacSweeper-<版本>.dmg`，同时支持 Apple 芯片和 Intel 芯片的 Mac（macOS 13 及以上）。对方打开 DMG，把 MacSweeper 拖到“应用程序”即可。

**关于签名：** 目前用的是本机临时签名。别人第一次打开时 macOS 会拦下，需要去“系统设置 → 隐私与安全性”底部点“仍要打开”（见上面“下载安装”），之后就能正常双击。

想去掉这个提示，需要加入 [Apple Developer Program](https://developer.apple.com/programs/)（每年 99 美元），然后：

```bash
# 只需一次：保存公证凭据（密码用 appleid.apple.com 生成的 App 专用密码）
xcrun notarytool store-credentials macsweeper --apple-id 你的AppleID --team-id 你的TEAMID

# 之后每次发布
SIGN_IDENTITY="Developer ID Application: 你的名字 (TEAMID)" NOTARY_PROFILE=macsweeper ./scripts/make-dmg.sh
```

脚本会自动正式签名、提交苹果公证并把公证结果附到 DMG 上。

### 自定义规则

点界面右上角的规则按钮（或者直接编辑 `~/Library/Application Support/MacSweeper/自定义规则.json`，英文系统上叫 `custom-rules.json`，两个名字都认），第一次会生成一份带示例的文件。每条规则的写法：

```json
{
  "name": "某某 App 的缓存",
  "detail": "说明文字（可选）",
  "safety": "review",
  "contents": "~/Library/Application Support/某某/Cache",
  "quitApps": ["com.example.app"]
}
```

- `safety`：`safe`（可放心清理）/ `review`（需确认，默认）/ `reportOnly`（只报告）
- 目标三选一：`contents`（清理目录里的每一项）、`paths`（清理这些路径，可以用 `*`）、`files`（如 `{"in": "~/Downloads", "extensions": ["zip"]}`）
- 可选：`quitApps`（这些 App 运行时不清理）、`tool` 和 `iconApp`（放进“AI 工具与项目”分组并显示图标）、`enabled: false`（暂时停用）
- 路径必须以 `~/` 开头；自定义规则同样受所有安全护栏保护。改完保存，点“重新扫描”生效

### 翻译

英文翻译在 `scripts/translations.py` 里。改了界面文字或规则后运行 `python3 scripts/translations.py`：检查每句都有翻译、占位符对得上，并生成 `Resources/en.lproj/Localizable.strings`。自检程序会检查每条内置规则都有翻译。

### 卸载 App

切到顶部的“卸载 App”。很久没用的（超过 90 天没打开或从没打开过）排在前面。选中一个 App 按 **⌘⌫**，或者右键 →“卸载…”，或者把 App 拖进窗口、拖到程序坞里的 MacSweeper 图标上。

**在访达里卸载**：在“应用程序”里右键一个 App →“服务”→“用 MacSweeper 卸载”（MacSweeper 要放在“应用程序”文件夹里并打开过一次）。想要快捷键：“系统设置 → 键盘 → 键盘快捷键 → 服务 → 文件和文件夹”，给“用 MacSweeper 卸载”设一个。

**拖进废纸篓时提醒**：你直接把 App 拖进废纸篓时，MacSweeper 会发现它从“应用程序”里消失了，找出它留下的文件，发通知问你要不要一起清理（点通知打开确认清单）。需要 MacSweeper 开着（关掉窗口也行，它会在后台继续运行）；不需要任何特殊权限。App 更新、挪到子文件夹、还装着另一份同样的 App 时不会提醒。可以在“卸载 App”页面关掉。命令行：`sweep apps`、`sweep uninstall <App名> --dry-run`。

快捷键只打开**确认清单**，不会直接删除。清单分组：

| 分组 | 默认 |
|---|---|
| App 本体 | 一定会删 |
| ID 完全对得上的缓存、设置；你账户下的开机自启项（会先停掉） | 勾选 |
| 可能有你数据的（应用数据、沙盒）；按名字找到、不确定是不是它的 | 不勾 |
| 同一厂商其他 App 还在用的共享数据；系统级后台服务 | 不会动，只告诉你 |

安全措施：还装着另一份同 ID 的 App（比如 Claude 和它的旧版备份）时，只移走这一份 App 本体，缓存设置都不动；苹果自带的 App、MacSweeper 自己、你加进保护名单的 App（右键菜单）不能卸载；正在运行的要先退出；确认窗口的默认按钮是“取消”，回车和 Esc 都只会取消；勾选了超过 100MB 可能有你数据的项目会再确认一次；归系统所有的 App（比如从 App Store 装的）交给访达移到废纸篓，和你手动拖一样由访达弹出密码框（第一次会问能不能让 MacSweeper 控制访达）；App 的整个数据文件夹（~/Library/Containers 里）新版 macOS 只允许访达动，也交给访达；全部只移到废纸篓，可以“撤销这次卸载”。用 Homebrew 装的 App 会提示你改用 `brew uninstall`。

### 重复文件

切到“重复文件”，点“开始查找”。只看桌面、文稿、下载、影片等文件夹里 1MB 以上的文件；先比大小，再比开头结尾，最后逐字节比对内容，名字不同也能找出来。

- **克隆副本**（比如在访达里按 ⌘D 复制的）在硬盘上共用一份空间，会单独标注，不算进可腾出的空间
- **不碰**：项目文件夹（每个项目都要用自己那份字体、图片）、node_modules 等程序依赖、App 自己管理的缓存和媒体库（剪映、音乐 App 等）
- 默认**一个都不勾**。“每组只留一份”会保留建议的那份（优先不在“下载”里、名字不像“(1)”“副本”的，再选最早的），其余勾上
- 每组至少留一份，勾不了全部；清理前再核对一遍内容，后来改过的不删；可以撤销
- 命令行：`sweep dupes`（只列出来）

### 空间地图

切到“空间地图”，点“开始扫描”（整个主目录大约半分钟）。色块越大占得越多，点文件夹的色块往里看，顶部路径可以点回去，右边是从大到小的清单。硬链接只算一次。只看不删，右键可以在访达中显示。命令行：`sweep map [文件夹]`。

### 撤销

每次清理、卸载、重复文件清理都是一条记录，“清理垃圾”页面顶部列出最近几条，每条都能单独撤销（只要文件还在废纸篓里）；卸载和重复文件页面的“撤销”只撤销自己刚才那一次。命令行：`sweep undo` 列出记录并撤销最近一次，`sweep undo 2` 撤销第 2 条。原位置已经有新文件的（比如 App 重新生成了缓存）不会覆盖。记录存在 `~/Library/Application Support/MacSweeper/trash-history.json`，最多留 30 条。

### 总检查（改完代码跑这一个）

```bash
./scripts/check.sh
```

依次：编译全部 → 自检 → 翻译检查 → 打包 .app。任何一步失败就停。发版前再运行 `./scripts/make-dmg.sh`。

### 自检

```bash
./scripts/selftest.sh
```

检查安全护栏、残留判断、浏览器缓存识别、去重、大小计算、运行检查、撤销、自定义规则、卸载 App、拖进废纸篓提醒、重复文件、空间地图、废纸篓入口、撤销历史、苹果系统缓存、简单模式范围等 150 项关键逻辑。测试文件都建在临时目录里，不碰真实文件；不需要 Xcode。改了 `SweeperCore` 之后先跑一遍。

### 命令行

```bash
swift build -c release
```

编译出来的程序在 `.build/release/sweep`。

```bash
.build/release/sweep                   # 扫描，只看不删
.build/release/sweep scan --detail     # 扫描，并列出每条规则里最大的项目
.build/release/sweep clean --dry-run   # 预览要清理的内容
.build/release/sweep clean             # 清理“可放心清理”的项目（会要求输入 y 确认）
.build/release/sweep clean installers  # 只清理某一条规则
```

## 安全设计

**五种分类，一套颜色**（全软件统一）：
- 蓝 · **可随时清理**：缓存、日志，删了会自动重建
- 黄 · **需重点查看**：安装包、大文件、旧对话等，可能有你想留的
- 红 · **不能删除**：聊天记录、App 的整体数据，只告诉你占多大
- 灰 · **正在使用，先别动**：App 开着，退出后就能清
- 灰 · **不认识，只列出来**：主目录里的隐藏文件夹、“资料库”里的程序数据文件夹中，工具认不出主人的那些（超过 100MB）。不提供删除，可以导出清单去问

**深度卸载**：卸载 App 时打开这个开关，会把它留下的相关文件全部勾上（包括可能有你数据的那组，标成红色），卸载后清掉它的隐私权限记录。和别的 App 共用的文件、系统级的后台服务仍然不动。

**让安全看得见**（给别人用时最重要的部分）：
- 每条规则都有三档“删了会怎样”标签：**会自动重建**（缓存日志）/ **要重新下载**（安装包、依赖、旧对话）/ **找不回来**（你的数据、作品）
- 展开任何一类都有说明卡：这是什么、删了会怎样、我们怎么知道的
- “需确认”的类别要先展开看过一次，才能整类勾选；“找不回来”的只能逐项勾，确认窗口里单独标红
- 第一次扫描什么都不预先勾选；确认窗口按类别列明细，不只报个数
- 大文件显示类型（视频/安装包/压缩包/虚拟机…）、是不是从网上下载的（来源网站）、最后打开时间，可以预览
- “导出清单”把要清理的东西存成文本文件，可以发给懂的人或问 AI；右上角盾牌图标是“安全说明”页

- **所有“移到废纸篓”只有一个入口**（`TrashService.swift` 里的 `TrashSession`）：清理垃圾、卸载 App、重复文件都调它。路径护栏、操作日志、撤销记录只在这一处实现，改功能碰不到安全代码

- **只移到废纸篓**，不会永久删除，误删了可以从废纸篓还原
- 清理前一定会列出清单并要求确认，也可以用 `--dry-run` 只预览
- 只处理用户主目录里的文件；桌面、文稿、下载等目录本身受保护
- 微信、Chrome、Docker、iPhone 备份、废纸篓的整体数据只报告大小，只清理其中确定是缓存的部分
- 相关 App 正在运行时（微信、Chrome 等）不允许清理它的缓存，清理那一刻还会再检查一次
- “退出并清理”像按 ⌘Q 一样让 App 正常退出；20 秒内没退出（比如在等你保存）就停下来提醒，不会强制关闭。“需确认”的项只帮你退出 App，要删哪些仍由你勾选；命令行程序不会被结束
- 浏览器类缓存只删 Cache、Service Worker 缓存等可重建的目录，不碰书签、密码、Cookie 和网站数据
- 大文件查找跳过 `~/Library`、隐藏目录（.git、.codex 等）、node_modules、数据库文件和 App 数据包（如照片图库），默认不勾选
- AI 项目只清理能重新安装的依赖，不碰 dist、build 等可能是成果的目录；整个项目文件夹只列出来，由你自己决定删不删
- 已卸载 AI 工具的文件夹里如果装着命令行工具（有 bin 目录），一律不动——有些工具的安装器会把 `claude`、`codex` 这类命令装在自己的文件夹里
- Codex 正在运行（桌面版或命令行）时，不清理它的对话和日志；最近 7 天内的备份不算
- 判断"已卸载 App 的残留"很保守：同一厂商还有 App 装着、名字对得上已安装的 App、最近 30 天有改动，都不算残留
- 应用缓存跳过苹果系统自带的缓存：除了 `com.apple.` 开头的，还有 CloudKit（iCloud 同步）、GeoServices（定位）、FamilyCircle（家人共享）等不带前缀的系统缓存
- 简单模式只扫“可放心清理、会自动重建”的规则，并且不读桌面、文稿、下载，不会因此弹出权限窗口
- 大文件在 iCloud 里（比如开了“桌面与文稿同步到 iCloud”）会单独标出来，确认窗口里也会提醒“所有设备都会删除”
- 每一次操作都会记录在 `~/Library/Logs/MacSweeper/operations.log`

## 隐私

- 唯一的联网：每天去 GitHub 查一次最新版本号（只查版本号，不自动下载）。在“安全说明”页可以关掉，关掉后完全不联网
- 不收集使用数据，不上传文件、清单或任何信息；所有扫描都在你自己的电脑上完成
- “反馈问题”只带 App 版本和系统版本，由你自己发出（邮件或 GitHub）

## 代码结构

| 文件 | 作用 |
|---|---|
| `Sources/SweeperCore/Rules.swift` | 清理规则库：扫哪些地方、安全等级。想新增清理项目就改这里 |
| `Sources/SweeperCore/Scanner.swift` | 并行扫描、计算占用空间 |
| `Sources/SweeperCore/Cleaner.swift` | 路径安全检查、移到废纸篓、操作日志 |
| `Sources/sweep/main.swift` | 命令行界面 |
| `Sources/MacSweeper/` | SwiftUI 图形界面：`SweepModel` 管状态，`ContentView` 管布局，`Banners`、`RuleRow`、`Components` 是各部分 |
| `Sources/SweeperCore/Finders.swift` | 浏览器缓存、已卸载 App 残留、大文件的查找逻辑 |
| `Sources/SweeperCore/AIRules.swift` | AI 工具的清理规则，按工具分组 |
| `Sources/SweeperCore/AIFinders.swift` | AI 项目和依赖、Codex 旧对话、已卸载 AI 工具的查找逻辑 |
| `scripts/build-app.sh` | 把图形界面打包成 .app |
| `scripts/make-icon.swift` | 生成 App 图标 |
| `Sources/SweeperCore/SizeCalculator.swift` | 计算占用空间：用底层 fts 遍历，并记住算过的文件夹 |
| `Sources/SweeperCore/TrashService.swift` | 唯一的“移到废纸篓”入口：护栏、日志、撤销记录 |
| `Sources/SweeperCore/Undo.swift` | 撤销历史：逐条撤销 |
| `scripts/check.sh` | 总检查：编译、自检、翻译、打包 |
| `Sources/SweeperCore/Uninstaller.swift` | 卸载 App：App 清单、找相关文件并分组、执行卸载 |
| `Sources/MacSweeper/UninstallModel.swift`、`UninstallView.swift` | 卸载 App 的界面 |
| `Sources/SweeperCore/Duplicates.swift`、`Sources/MacSweeper/Duplicates*.swift` | 重复文件 |
| `Sources/SweeperCore/DiskMap.swift`、`Sources/MacSweeper/DiskMapView.swift` | 空间地图（含色块排列算法） |
| `Sources/SweeperCore/CustomRules.swift` | 读取和检查自定义规则 |
| `Sources/selftest/main.swift` | 自检程序 |
| `scripts/selftest.sh` | 运行自检 |
| `scripts/translations.py` | 英文翻译表，检查并生成翻译文件 |
| `Sources/SweeperCore/RunningApps.swift` | 判断哪些 App、命令行程序正在运行，文件夹属于哪个 App |
| `Sources/SweeperCore/Localization.swift` | 翻译函数 `L()` |
| `scripts/make-dmg.sh` | 生成分发用的 DMG 安装包，可选签名和公证 |

## 权限

废纸篓、部分 App 容器等目录受 macOS 隐私保护。要扫描它们，需要在“系统设置 → 隐私与安全性 → 完全磁盘访问权限”里授权 MacSweeper（用命令行时授权“终端”）。

## 开源协议

[MIT](LICENSE)
