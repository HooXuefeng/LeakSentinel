# SnowLens

<p align="center">
  <img src="assets/snowlens-icon.png" width="148" alt="SnowLens icon">
</p>

<p align="center"><strong>前端源码与敏感信息暴露分析工作台</strong></p>

SnowLens 面向经过授权的 Web 安全评估，负责发现前端资源、恢复 Source Map 源码、识别 API 与环境地址，并将经过遮罩的候选发现交给 SnowEdge 继续验证和管理。

界面遵循 [Snow 产品视觉规范](design/SNOW_DESIGN_SYSTEM.md)，与 SnowEdge、SnowRelay 共用靛青、薄荷绿和风险色，并提供 90%–130% 五档显示大小。

```mermaid
flowchart LR
    A[页面或本地文件] --> B[JS 资源发现]
    B --> C[Source Map 定位]
    C --> D[源码恢复]
    D --> E[API / Secret / PII 分析]
    E --> F[人工核验]
    F --> G[SnowEdge Finding / Evidence]
```

## 当前能力

| 能力 | 说明 |
| --- | --- |
| 在线分析 | 获取目标页面及同源 JavaScript，默认不跟随重定向 |
| Source Map | 识别注释引用、可选同名 `.map`，解析 `sources` 与 `sourcesContent` |
| 本地分析 | 支持拖入或选择 JS、MJS、Map、JSON、TXT |
| 暴露识别 | API、WebSocket、内网地址、测试环境、对象存储、调试信息 |
| 敏感信息 | 私钥、JWT、云访问密钥、敏感变量、邮箱、手机号、身份证候选 |
| 规则扩展 | 在桌面端添加自定义 Regex、风险等级及遮罩策略 |
| 项目恢复 | `.snowlens` 保存配置、规则、资源、Finding 和恢复源码 |
| 结果导出 | JSON、CSV、HTML、SnowEdge 联动包 |

## Snow 工具链

```mermaid
flowchart LR
    L[SnowLens<br>前端泄露发现] --> E[SnowEdge<br>验证与证据管理]
    E --> R[SnowRelay<br>客户数据转换与交付]
```

SnowLens 导出的 `*.snowedge.json` 不包含口令明文，敏感命中默认保持遮罩。导入 SnowEdge 后仍以候选 Finding 处理，需要测试人员结合授权范围和实际 Evidence 复核。

## Windows 使用

### 源码启动

双击 `START.bat`。第一次启动会在项目目录创建独立 `.venv` 并安装依赖，后续直接打开桌面窗口。

### 构建 EXE

双击 `BUILD_EXE.bat`。构建环境与运行环境分离，完成后的程序位于：

```text
dist\SnowLens.exe
```

### 命令行

```powershell
python snowlens_cli.py --target https://example.com --format all
python snowlens_cli.py --files app.js app.js.map --format snowedge
python snowlens_cli.py --target https://example.com --stdout
```

`--stdout` 输出 SnowEdge 联动 JSON，便于受控工具链适配器调用；运行日志写入标准错误，不污染结构化结果。

## 默认边界

- 仅分析同源资源
- 不自动跟随重定向
- 不执行目录爆破
- 不执行口令测试
- 不发送漏洞利用 Payload
- Secret 与 PII 默认遮罩
- 网络目标仅限合法、明确授权的安全测试

候选发现只表示规则命中，不自动等同于已确认漏洞。

## 仓库结构

```text
snowlens_core.py       扫描、规则、项目与导出逻辑
snowlens_qt.py         桌面界面
snowlens_cli.py        命令行与工具链入口
assets/                图标源文件及多尺寸应用图标
START.bat              源码版一键启动
BUILD_EXE.bat          Windows EXE 构建
```

## License

SnowLens 使用 [GNU General Public License v3.0 or later](LICENSE)。
