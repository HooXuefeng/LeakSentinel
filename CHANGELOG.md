# Changelog

## Unreleased — 统一视觉规范

- 与 SnowEdge、SnowRelay 统一浅色工作台配色、220px 侧栏和文字层级。
- 新增 90%、100%、110%、120%、130% 五档显示大小并记住选择。
- 深色模式改用靛青深灰表面，移除接近纯黑的面板和代码区。
- 统一消息框、输入区、代码区、状态色和品牌图标尺寸。
- 增加共享视觉规范文档。
- 构建使用项目独立 PyInstaller 缓存，避免多个 Snow 工具同时构建时互相清理依赖；排除与 Windows 系统 ICU/UCRT 冲突的错误收集项，并在打包后自动执行真实启动检查。
- 桌面依赖改为 SnowLens 实际使用的 PySide6 Essentials，减少无关 Qt Addons 下载与发布体积。

## [1.1.0] - 2026-09-15

### Product

- Renamed the application and repository identity to SnowLens.
- Added the Snow product-family icon to the window and Windows build.
- Increased secondary text and table-header sizes and applied the indigo/mint theme.

### Workflow

- Project files now preserve scan resources, findings, recovered sources and statistics.
- Added drag-and-drop import for local JavaScript and Source Map files.
- Added a CLI and password-free SnowEdge interchange export.
- Added isolated source bootstrap and Windows EXE build scripts.

### Repository

- Added GPL-3.0-or-later licensing, `.gitignore`, packaging metadata and illustrated documentation.

## [1.0.0] - 2026-08-17

### UI

- Rebuilt the desktop interface around a list + inspector workflow.
- Added custom frameless title bar.
- Removed dashboard/card-heavy home page.
- Added compact resource pipeline.
- Added dual light/dark neutral themes.
- Reworked Findings and Resources into master-detail views.
- Reduced visual noise, rounded cards, borders, and decorative graphics.

### Core

- Source Map discovery and parsing
- sources / sourcesContent recovery
- endpoint, infrastructure, Secret and PII analysis
- local JS / map analysis
- custom rules
- JSON / CSV / HTML reports

### UI polish

- Refined scan page numeric steppers with custom +/- controls.
