# ArmorLab-X 统一安全实战平台架构

## 1. 平台目标

ArmorLab-X 是本地优先、AI 辅助的安全实战学习平台。它统一课程、Runner、证据和报告流程，但不把不同上游靶场的源码、许可证和运行环境混成一个单体应用。

平台覆盖：

- Android：APK、DEX、Kotlin/Java、JNI、ELF、ARM64、Frida、移动端存储与网络。
- Windows：.NET、PE、x64、Native、DLL、设备密钥和授权机制。
- 网络渗透：网络基础、资产发现、服务识别、流量分析、Web、网络服务和内网分段。
- 系统安全：Linux/Windows 主机配置、权限、服务、日志和加固。
- 授权系统工程：在线激活、设备登记、席位限制、离线签名许可证、续期、撤销和完整性校验。

## 2. 统一架构

~~~text
ArmorLab-X
|
+-- Curriculum
|   +-- MASDojo / Android
|   +-- LicenseLab / Android + Windows + Server
|   +-- NetworkLab / Network + Web + Linux + Windows
|
+-- Learning Contract
|   +-- prerequisites / difficulty / status
|   +-- hint tiers / no-spoiler mode
|   +-- acceptance / grader contract
|
+-- Evidence & Reporting
|   +-- OBSERVED / INFERRED / UNKNOWN
|   +-- artifact hashes / tool versions / logs
|   +-- findings / remediation / retest
|
+-- Local Runner Layer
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

课程章节只声明 lab_id 和证据要求，不直接执行任意系统命令。靶场生命周期由 Runner 管理，统一 UI 后续再调用受限 Runner 接口。

## 3. 核心组件

### Curriculum

- 维护章节、难度、前置依赖、学习目标、分层提示和验收条件。
- 状态分为 planned、implemented、verified。
- 不将讲义完成误报为靶场可用。

### Lab Catalog

- 唯一事实来源为 labs/catalog.toml。
- 记录上游 URL、固定 ref/commit、许可证、镜像引用与 digest、运行时、资源需求、隔离策略和验收状态。
- candidate、UNPINNED 或 digest 缺失的目标不得启动。
- 不同许可证的上游项目保持独立，不复制 GPL 源码到 Apache-2.0 主体。

### Runner

- Android Runner 管理 APK、模拟器、Logcat、Frida 记录和证据采集。
- Windows Runner 管理本地实验程序、进程/模块清单和调试证据。
- Network Runner 管理 Docker Compose 或专用 VM 生命周期。
- 所有 Runner 只接受 allow-list 中的目标 ID，不接受任意 shell、路径或 Docker 参数。
- reset 只影响当前 lab_id 的专属资源。

### AI Mentor

- 解释用户提供的源码、工具输出、请求响应和日志。
- 按观察点、原理提示、工具提示、完整讲解分层输出。
- 生成测试计划和证据报告，但不自动对网络目标发起扫描、利用、爆破或横向移动。
- 不持有 Docker Socket、任意 shell 或宿主机管理权限。

## 4. 网络靶场隔离基线

- 漏洞目标默认只绑定宿主机 127.0.0.1；内部服务只加入专用实验网络。
- 默认阻断漏洞目标公网出站，镜像下载在目标启动前完成。
- 禁止目标或攻击机容器挂载 Docker Socket、宿主机敏感目录或设备。
- 禁止 host network、privileged、host PID/IPC 和无必要的 Linux capabilities。
- 每个 lab_id 使用独立容器、网络和卷；reset 不得触碰其他项目资源。
- 启动前检查镜像 digest、端口冲突、资源余量、健康检查和隔离规则；任一关键检查失败则拒绝启动。

## 5. LicenseLab 授权模型

1. 设备登记创建每安装实例的设备密钥对。
2. 服务端保存设备公钥和账号/设备关系。
3. 服务端通过事务强制执行设备席位限制。
4. 服务端签发短期许可证，客户端使用固定公钥验签。
5. 离线模式使用有明确到期时间的有限租约。
6. 在线撤销立即生效，离线撤销在租约边界生效。
7. 设备指纹只作为风险信号，不作为唯一设备身份凭证。
8. 测试夹具提供确定性密钥、时间戳、设备 ID 和预期结果。

## 6. 证据契约

每项发现必须标记：

- OBSERVED：直接从源码、运行日志或可重复测试中观察到。
- INFERRED：有证据支持，但尚未直接验证。
- UNKNOWN：缺少源码、动态采集或受控实验，暂时无法确认。

每份报告记录样本 SHA-256、上游 commit、工具版本、命令、环境、预期结果、实际结果和限制条件。
