# ADR-0002：将网络与系统安全作为 ArmorLab-X 第三条课程主线

- Status: Accepted for implementation planning
- Date: 2026-12-16

## 背景

ArmorLab-X 已有 MASDojo Android 安全课程和自研 LicenseLab 授权机制课程。用户决定将网络渗透测试纳入同一平台，不另建独立产品。直接复制一个完整 Cyber Range 会重复课程管理、证据、进度和 AI 辅助能力，也会带来上游许可证与 Docker 管理权限风险。

## 决策

1. 增加 NetworkLab 课程线，覆盖网络基础、资产发现、流量分析、Web、网络服务、Linux、Windows、网络分段和报告。
2. 统一使用现有课程状态、前置依赖、证据标签和报告规范。
3. 通过独立 Network Runner 和 Lab Catalog 管理上游靶场；不把不同上游代码混入核心应用。
4. 第一批优先审查 OWASP Juice Shop；Knossos 作为多网段候选，完成完整审查后再决定是否接入。
5. StratoCyberLab、Labtainers 作为学习交互和实验设计参考；保留各自许可证边界。
6. GOAD 暂缓，直到有满足资源要求的专用主机或隔离远程实验环境。
7. AI Mentor 只负责解释、分析、提示和报告；不直接持有 Docker Socket 或自动执行网络攻击命令。

## 安全约束

- 目标仅在本地隔离或明确授权的实验网络运行。
- 默认只发布回环端口，默认阻断漏洞目标公网出站。
- 不允许目标或攻击机容器访问宿主机 Docker Socket。
- Runner 仅能管理当前 lab_id 的专属资源。
- 所有主动探测都必须受 catalog 中的实验范围约束。

## 后果

- Android、Windows、网络和系统安全课程共享一个课程与证据体系。
- 上游靶场可以独立更新，不强迫统一许可证。
- 首期开发聚焦 Juice Shop 的可重复部署和安全生命周期，不一次性引入整个多网段靶场。
- Network Runner、课程评分和统一 UI 仍需后续实现与验收。
