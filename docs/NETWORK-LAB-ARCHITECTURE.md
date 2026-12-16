# NetworkLab 与统一靶场架构

**状态：** 设计基线；不代表 Network Runner 或统一前端已实现。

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
         +-- Linux VM adapter
         +-- Windows VM adapter
         |
         +-- isolated upstream targets
             +-- Juice Shop
             +-- Knossos (after audit)
             +-- Labtainers (separate VM)
             +-- GOAD (deferred)
~~~

课程与 Runner 之间通过 lab_id 和 evidence contract 关联。课程本身不直接启动任意命令，也不持有 Docker 管理权限。

## 3. 组件职责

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

## 4. 靶场候选决策

| 项目 | 用途 | 当前决定 |
|---|---|---|
| OWASP Juice Shop | 第一批 Web/API 目标 | candidate；固定镜像并审查 Compose 后优先验收 |
| Knossos | 多网段网络服务实验 | candidate；先完整安全审计 |
| StratoCyberLab | 学习平台、插件、WebSSH、AI 交互参考 | reference-only；GPL-2.0 与 Docker Socket 边界 |
| Labtainers | 网络、流量、系统与逆向实验参考 | reference-only；专用 Linux VM，逐实验检查许可证 |
| GOAD | Windows Active Directory | deferred；当前 16GB 主机不满足其 GOAD-Light 建议内存 |

不将自主渗透代理作为默认教学 Runner。AI 的默认角色是导师、分析助手和报告助手，而不是自动攻击控制器。

## 5. 隔离基线

- 漏洞目标只绑定 127.0.0.1；内部服务仅加入专用实验网络。
- 禁止目标容器使用 host network、privileged、host PID/IPC 或无必要的设备映射。
- 目标容器不挂载 Docker Socket，不挂载宿主机敏感目录。
- 默认阻断漏洞目标公网出站；镜像下载在目标启动前完成。
- 每个 lab_id 使用独立网络、容器、卷和命名空间；reset 只删除本实验资源。
- Docker 控制权限只留在本机 Runner 控制面；不暴露给 AI、课程内容或不可信插件。
- 启动前检查端口冲突、镜像固定、资源余量、健康检查和网络规则；任一关键检查失败则拒绝启动。

## 6. 统一实验生命周期

1. 用户从课程章节选择一个 lab_id。
2. Runner 读取 catalog，确认状态为 audited/verified，且 ref 与 image digest 均固定。
3. Preflight 检查 Docker/VM、资源、端口、网络隔离和本地绑定。
4. 用户明确确认后启动专属实验环境。
5. Runner 记录目标地址、容器状态、镜像 digest、工具版本和健康检查结果。
6. 学习者在实验终端内操作；AI 仅辅助解释已提供的输出和证据。
7. 完成后收集脱敏证据、停止实验；用户可确认 reset。
8. 自动验收和人工复核通过后，课程状态才可更新为 verified。

## 7. 第一阶段范围

第一阶段只做可验证的最小闭环：

- 建立 NetworkLab 10 章课程和前置依赖图。
- 建立 catalog 元数据与校验。
- 审查并固定 OWASP Juice Shop 的版本和镜像 digest。
- 实现 Network Runner 的 Docker Compose 生命周期和隔离检查。
- 完成 Juice Shop 的 start / status / stop / reset / health / evidence 测试。
- 在上述工作验收前，不导入 Knossos 的 28 个目标，也不部署 GOAD。

## 8. 完成标准

- CI 校验所有课程 ID、章节文件、前置依赖和循环依赖。
- candidate 或 unpinned 目标无法启动。
- 目标端口只能在本机访问，内部网络不可从宿主机任意访问。
- reset 仅影响当前实验，且可重复执行。
- 启动、停止、健康检查和证据记录均有自动化测试。
- 任何已标记为 verified 的实验都有固定版本、镜像 digest、复现步骤和实际验收证据。
