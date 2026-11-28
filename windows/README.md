# 搞门户 Windows 1.20

支持 Windows 10/11 x64。安装后从开始菜单打开「搞门户」。启动台、工作场景、账号库、下载中心、邮件中心和设置在 Microsoft Edge WebView2 窗口中运行。窄窗会收起部分导航，常用操作仍可通过键盘访问。贴边悬浮启动台支持左侧、右侧及自由浮动。窗口内可按 `Ctrl+Alt+P` 显示或隐藏悬浮启动台。

关闭主窗口后，搞门户继续在 Windows 通知区域运行。在通知区域单击图标，或右键选择「打开搞门户」，即可恢复原窗口。重复打开同一资料目录时会复用原窗口。通知区域的溢出菜单也可能收纳应用图标。选择「退出搞门户」会关闭应用与悬浮窗。发送中的邮件需先完成。退出确认会保留邮件草稿，进行中的下载会暂停并保留可用断点。

## 安装和资料

当前公开发布的安装包为 `GaoMenHu-Windows-1.20-build9-x64-Setup.exe`。此源码构建的 1.20 候选包为构建 10。安装只针对当前用户，程序默认位于 `%LOCALAPPDATA%\Programs\GaoMenHu`，可沿用现有安装目录原地升级。桌面窗口需要 Microsoft Edge WebView2 Evergreen Runtime（x64）。若系统缺少运行时，安装程序会运行随包提供的微软引导程序。如果启动时提示运行时不可用，请在系统中安装或修复 WebView2 后重开搞门户。可用 PowerShell 核对下载的公开安装包的 SHA-256。

```powershell
Get-FileHash .\GaoMenHu-Windows-1.20-build9-x64-Setup.exe -Algorithm SHA256
Get-Content .\GaoMenHu-Windows-1.20-build9-x64-Setup.exe.sha256
```

网站库和下载、邮件数据继续使用 `%LOCALAPPDATA%\MenDao`。安装、升级和卸载均保留资料。安装前可在搞门户设置的「资料」中导出 ZIP。ZIP 和 JSON 导出只包含网站资料，密码由 Windows 当前用户的 DPAPI 保护。Mac 钥匙串中的密码需要在 Windows 上重新保存。

目录缺失时，首次运行创建六个示例网站。目录存在但完全为空时，页面提供「创建网站资料」。历史初始化证据、损坏的资料或中断的写入会进入恢复保护，并提示先检查资料。窗口选项和打开记录沿用旁边的 `MenDao.preferences.json`。

## 浏览器助手

安装程序默认向 Chrome 和 Edge 注册 `cn.mendao.bridge`，并把 v1.20 扩展存放在安装目录下的 `BrowserExtension`。在要使用的 Chrome 或 Edge 个人资料中打开扩展管理页，启用开发者模式，点「加载已解压的扩展程序」并选择该目录。可在「设置 → 浏览器」打开管理页和助手所在目录。

「设置 → 浏览器」可分别检测 Chrome 和 Edge 的浏览器、随包助手、原生主机登记与最近连接的资料。未收到近期连接时，可从目标浏览器资料打开助手，点击「重新连接」，再返回搞门户重新检测。诊断只使用本机登记、随包文件和助手上报的连接状态。

在各浏览器资料中打开扩展弹窗查看连接状态，必要时点「重新连接」。多个资料连接后，可在网站编辑器中指定资料。浏览器必须在所选网站的允许列表中。保存了网站密码时，在搞门户确认解锁，再从搞门户启动网站。助手在匹配的 HTTPS 登录页填入账号，用户自行完成提交。对于从 Mac 导入、原先用 Safari 的网站，请在网站编辑器中选择本机已安装的 Chrome、Edge 或 Firefox，再保存默认浏览器。浏览器切换由用户确认。

## 下载和邮件

- 下载中心支持 HTTP/HTTPS 直链复核、路径确认、暂停、继续、取消、重试、强 ETag 续传、SHA-256 校验和同名保护。Windows 通过目录和卷身份校验授权。已有下载队列会保留。旧版保存目录或从 Mac 迁入的目录可在下载中心重新确认。托盘提示与菜单显示进行中任务数，已知总大小时显示按字节计算的传输比例。
- 邮件中心可查看缓存、管理账号、收发、同步文件夹、编辑草稿、处理附件、提取验证码和管理别名。账号启用、网络连接、网页 OAuth 授权和发信均由用户触发。密码、OAuth 令牌和 Google 客户端密钥由当前 Windows 用户的 DPAPI 保护。
- 打开邮件中心会显示本机缓存收件箱。全部、未读、星标和有附件可与账号、文件夹和关键词组合筛选。正文与附件名仅搜索已缓存的内容。写信时自动保存本地草稿，并显示保存状态。
- 邮件资料备份保存发送防重状态，凭据和日常邮件缓存留在本机。应用会保护恢复后发送状态无法验证的草稿，避免误重发。遇到此类草稿请先在服务商侧核对。备份在原平台恢复。
- 邮件工具栏或系统托盘可显示邮件悬浮窗。平时保留窄条，鼠标悬停后展开，移开、点击窗外或按 `Esc` 收起。可以拖动到左右侧贴边或自由停放。默认显示本机缓存未读数，可在邮件设置中开启近期邮件预览。滚动预览时，收件箱、同步和写信仍固定在窗口下方。
- Windows 使用通知区域和系统窗口样式。字体、窗口边框和悬浮窗材质与 Mac 有可见差异。账号解锁使用 Windows 当前用户的 DPAPI 和应用内确认。网站图标支持常见位图及 ICO。

### Google 和 Microsoft 网页授权

在「邮件 → 邮件设置 → 模块设置 → 网页登录配置」填写本人或机构批准的 Google / Microsoft 客户端配置并保存。搞门户没有预置客户端 ID。配置完成后，从「添加邮箱」选择服务商并点击「网页登录添加」，在系统浏览器选定账号并同意访问，再回邮件中心看收发登录检查结果。检查不会发送测试邮件。QQ、网易和 mail.com 等按手动添加页填写服务商提供的授权码或应用密码。完整步骤见安装目录的「邮件授权配置.txt」或[项目邮件授权配置](../README.md#邮件授权配置)。

## GaoAction 交接

安装后，其他搞系列 Windows 应用可通过当前用户的 GaoAction 注册发现搞门户及其 `GaoCapabilities.json`。支持 `--gaoaction <交接包目录>` 的已安装接收方可通过注册接收投递。在「设置 → 资料」打开交接包、发起下载链接交接或查看结果汇总。发送前可选接收方并复核链接。接收方确认后可发送接收回执和最终结果。搞门户会校验期限、编号、关联请求及附件的 SHA-256。缺少相应能力声明的应用可用文件包手动交付。

## 开发与回归

在 Windows x64 上使用 Python 3.12 和 Inno Setup 6.5。PowerShell 7 可按下面的命令运行测试、构建安装包并在项目目录内冒烟。

```powershell
cd windows
python -m pip install -r requirements-dev.txt
$env:GAOMENHU_UI_TEST = '1'
python -m pytest -q
node --test ..\Tests\Extension.cjs
.\build.ps1 -SkipDependencies -InnoSetup 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
.\tests\install-smoke.ps1 -Setup .\dist\GaoMenHu-Windows-1.20-build10-x64-Setup.exe
```

本地安装冒烟以隔离目录运行。可用 `-PreviousSetup` 验证覆盖升级及原有站点、下载和邮件数据，也可用 `-LegacyExe` 传入 Windows 初版，验证原有站点和加密凭据。默认使用独立安装标识验证卸载及资料保留。如果本机的搞门户注册项为空，可加 `-Register` 验证正式注册。安装 Playwright Core 后加 `-PlaywrightPackage` 指向该软件包目录，可在干净的 Chrome、Edge 资料中测试随包原生助手。默认测试用临时主机名连接同一个随包程序，避免改动已有的正式助手注册。托盘和中文输入可用 `tests/native_desktop_smoke.py` 进行隔离验证。`python tests/native_visual_smoke.py after <截图目录>` 可在独立桌面采集两个悬浮窗的浅、深色 150% 截图。

单独运行开发窗口时，可给 `python launch.py` 传入 `--data-dir` 指向隔离资料。给独立浏览器进程设置 `GAOMENHU_DATA_DIR` 为同一绝对路径，可让其原生助手连接该资料。`--serve --no-browser` 只启动本地回环服务，适合测试。
