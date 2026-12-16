# Network Runner adapter

**状态：** 接口设计阶段，尚无可运行实现。

Network Runner 将本地网络靶场的生命周期接入 ArmorLab-X 统一课程与证据系统。它不负责开发漏洞目标，也不把 AI 导师变成自动攻击代理。

## 责任边界

- 读取经过审查的 labs/catalog.toml。
- 在用户明确启动后执行环境预检和靶场生命周期操作。
- 记录容器/虚拟机状态、目标地址、固定镜像版本和运行日志。
- 将实验元数据与脱敏证据写入统一 evidence 格式。
- 支持停止、重置和清理，并报告实际结果。

## 适配器接口（设计）

每个运行时适配器应提供等价操作：

- list_labs：列出可用实验及状态。
- preflight(lab_id)：验证 Docker/VM 运行时、资源、版本、端口和网络策略。
- start(lab_id)：启动指定实验。
- status(lab_id)：返回 STOPPED、STARTING、READY、DEGRADED、STOPPING 或 FAILED。
- stop(lab_id)：停止指定实验。
- reset(lab_id)：清理实验数据并恢复初始状态；执行前必须确认。
- collect_evidence(lab_id)：收集状态、版本、健康检查和用户选择的实验日志。

该接口是设计约定，不代表以上函数已经实现。

## 安全要求

1. 目标服务默认只绑定 127.0.0.1；内部服务只加入专用实验网络。
2. 不使用 host network，不把 Docker Socket 挂载到攻击机或目标容器。
3. 不默认使用 privileged、host PID、host IPC、设备直通或宿主机敏感目录挂载。
4. 实验容器默认禁止公网出站；确需联网下载镜像时，在启动实验前完成下载，不在漏洞目标运行时开放通用出站。
5. AI 导师没有 shell、Docker API 或任意命令执行权限。AI 可解释证据、提出下一步观察建议；执行操作由用户在实验攻击机内明确完成。
6. 容器管理权限只属于本机 Runner 控制面；若后续采用服务进程，必须经最小权限 broker 转发有限操作，不直接暴露 Docker Socket。
7. reset 只作用于当前 lab_id 的专用网络、容器和卷，不得清理其他项目资源。
8. 每次启动都记录 catalog 版本、镜像 digest、端口映射和隔离策略。

## 首批运行时

- Docker Compose：优先用于 Juice Shop 等 Web 与网络服务靶标。
- VM adapter：后续用于 Windows 主机、Linux 主机和 Active Directory 环境。
- 不把 Docker 容器内核行为当作真实 Windows/Linux 内核漏洞的等价验证。

## 完成标准

- 对每个 lab_id 有启动、状态、停止、重置和失败路径测试。
- 端口和网络隔离检查失败时拒绝启动。
- 重置只删除该实验专属资源。
- 运行结果可重复，日志和证据能追溯到固定镜像 digest。
