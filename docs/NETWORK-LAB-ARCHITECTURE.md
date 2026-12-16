# NetworkLab 与统一靶场架构

**状态：** 统一课程线、靶场目录和本地 Runner CLI 骨架已建立；尚无网络靶场达到 verified，当前 Runner 会拒绝启动所有候选目标。

## 1. 目标

把网络渗透测试加入 ArmorLab-X 的课程、证据和进度体系，同时保留每个上游靶场独立运行、独立升级和独立许可证边界的能力。避免重新开发成熟的漏洞 Web 应用、网络拓扑和教学目标。

## 2. 统一平台结构

~~~text
ArmorLab-X
|
+-- Curriculum
|   +-- MASDojo / Android
|   +-- LicenseLab / Android + Windows + Server
|   +-- NetworkLab / Network + Web + Linux + Windows
|
+-- Learning & Evidence Contract
|   +-- prerequisites / status / acceptance
|   +-- OBSERVED / INFERRED / UNKNOWN
|   +-- artifact hash / tool versions / logs
|
+-- Local Lab Control Plane
    +-- Android Runner
    +-- Windows Runner
    +-- Network Runner
         +-- Docker Compose adapter
         +-- Linux VM adapter (planned)
         +-- Windows VM adapter (planned)
         |
         +-- isolated upstream targets
             +-- Juice Shop (candidate)
             +-- Knossos (audit required)
             +-- Labtainers (separate VM reference)
             +-- GOAD (deferred)
~~~

课程与 Runner 之间通过 lab_id 和 evidence contract 关联。课程本身不直接启动任意命令，也不持有 Docker 管理权限。

## 3. 当前实现

- NetworkLab 10 章课程和前置依赖图已存在。
- labs/catalog.toml 是唯一靶场清单。
- Juice Shop v20.5.0 的本地 Compose 配置已暂存，限制为 127.0.0.1:3000、internal Docker bridge、非 root 用户、cap_drop ALL、no-new-privileges 和资源上限。
- runner/network/labctl.py 已实现 list、doctor、preflight、start、status、stop、reset 的 CLI 骨架。
- Runner 只允许 status=verified、上游 ref 固定、镜像 digest 固定且 Compose 安全检查通过的条目。
- Juice Shop 当前仍为 candidate，镜像 digest 未固定，实际 Windows 主机运行尚未验收，因此 preflight 必须返回 BLOCKED。
- 尚未实现统一学习 UI、Web API Runner 控制面、VM 生命周期适配器或证据自动采集。

## 4. 组件职责

### Curriculum

- 提供章节、难度、前置依赖、学习目标和验收条件。
- 标记 planned / implemented / verified，不能将讲义完成误报为靶场可用。
- 为新手提供分层提示，但默认不直接泄露完整解法。

### Lab Catalog

- 记录上游 URL、固定 ref、许可证、镜像 digest、运行时、资源需求、隔离策略和验收状态。
- candidate 或 UNPINNED 项目必须被 Runner 拒绝启动。
- 每次实验启动都记录实际镜像 digest 和 catalog 版本。

### Network Runner

- 管理本地 Docker Compose 或专用 VM 生命周期。
- 执行 preflight、start、status、stop、reset 和 evidence collection。
- 仅管理当前 lab_id 对应的资源，防止误删其他容器或数据卷。
- 不提供任意 Docker API 或任意宿主机命令给 AI。

### AI Mentor

- 读取课程元数据、用户明确提供的证据和脱敏日志。
- 生成下一步观察建议、解释协议与结果、协助整理报告。
- 不自动对网络目标发起扫描、利用、爆破或横向移动。
- 任何执行动作由学习者在明确的本地实验环境中操作。

## 5. 上游项目审计结论

| 项目 | 用途 | 当前决定 |
|---|---|---|
| OWASP Juice Shop | 第一批 Web/API 目标 | candidate；tag 已固定到 v20.5.0，OCI digest 和主机运行验收待完成 |
| Knossos | 多网段网络服务实验 | candidate；发现端口绑定、Docker Socket、默认密钥和镜像固定问题，不运行原版 Compose |
| StratoCyberLab | 学习平台、插件、WebSSH、AI 交互参考 | reference-only；GPL-2.0 与 Docker Socket 边界 |
| Labtainers | 网络、流量、系统与逆向实验参考 | reference-only；专用 Linux VM，逐实验检查许可证 |
| GOAD | Windows Active Directory | deferred；当前 16GB 主机不满足 GOAD-Light 的 20GB RAM 建议 |

具体源码证据和固定 ref 见 docs/UPSTREAMS.md 与 docs/OPEN-SOURCE-PENTEST-LABS-RESEARCH.md。

## 6. 隔离基线

- 漏洞目标只绑定 127.0.0.1；内部服务仅加入专用实验网络。
- 禁止目标容器使用 host network、privileged、host PID/IPC 或无必要的设备映射。
- 目标容器不挂载 Docker Socket，不挂载宿主机敏感目录。
- 默认阻断漏洞目标公网出站；镜像下载在目标启动前完成。
- 每个 lab_id 使用独立网络、容器、卷和命名空间；reset 只删除本实验资源。
- Docker 控制权限只留在本机 Runner 控制面；不暴露给 AI、课程内容或不可信插件。
- 启动前检查端口冲突、镜像固定、资源余量、健康检查和网络规则；任一关键检查失败则拒绝启动。

## 7. 第一阶段范围

1. 完成 Juice Shop 的上游 tag/commit、许可证和镜像 digest 固定。
2. 运行 CI 的课程、catalog、Runner 单元测试和 Compose 配置检查。
3. 在 Windows + Docker Desktop 环境完成启动、健康检查、浏览器访问、停止和 reset。
4. 保存镜像 digest、端口映射、容器状态和运行日志。
5. 所有验收通过后，将 catalog 状态从 candidate 提升为 audited/verified；未通过则保持阻断。

在上述工作验收前，不导入 Knossos 的完整多网段目标，不部署 GOAD，也不启用 phishing、payload delivery、persistence 或 C2 训练模块。

## 8. 完成标准

- CI 校验所有课程 ID、章节文件、前置依赖和循环依赖。
- candidate 或 unpinned 目标无法启动。
- 目标端口只能在本机访问，内部网络不可从宿主机任意访问。
- reset 仅影响当前实验，且可重复执行。
- 启动、停止、健康检查和证据记录均有自动化测试。
- 任何已标记为 verified 的实验都有固定版本、镜像 digest、复现步骤和实际验收证据。
