# LeakSentinel v1.0

> Front-end Source & Exposure Analysis Workbench  
> 前端源码与敏感信息泄露分析工作台

LeakSentinel 面向授权 Web 安全评估，组合：

- Source Map 发现与源码恢复
- API / 路由 / 环境地址识别
- Secret / PII / 调试信息分析
- 本地 JavaScript / `.map` 分析
- JSON / CSV / HTML 报告

## v1.0 UI

v1.0 不再使用“大屏驾驶舱”“卡片堆叠”或装饰性图表。

当前信息架构以成熟桌面工具为目标：

```text
Sidebar
  ├─ 工作台
  ├─ 扫描
  ├─ 资源
  ├─ 发现
  ├─ 源码
  ├─ 规则
  └─ 项目设置

Main
  ├─ Command Bar
  ├─ 主列表
  └─ Inspector
```

### 工作台

- 当前目标
- 资源 / Source Map / 源码 / 发现四个无框指标
- Findings 主列表
- 右侧 Inspector
- 小型资源链路

### 视觉原则

- 浅色 / 深色双主题
- 低饱和灰、灰绿、灰蓝
- 极少圆角
- 不使用阴影
- 不堆叠卡片
- 不使用霓虹安全蓝
- 风险色只用于有意义的状态
- 表格和列表是主要信息载体
- 详情使用右侧 Inspector

v1.0 使用自绘标题栏，因此 Windows 系统标题栏颜色不会覆盖软件视觉。

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
python leaksentinel_qt.py
```

Windows:

```text
start_leaksentinel.bat
```

Debug:

```text
debug_leaksentinel.bat
```

## Safety

默认：

- Same-origin
- 不自动跟随重定向
- 不做目录爆破
- 不做口令测试
- 不发送漏洞利用 Payload
- Secret / PII 默认遮罩

仅用于合法、授权的安全测试。
