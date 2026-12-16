# 项目路线图

## 阶段 0：上游审查（当前）

- [x] Identify OWASP MAS Crackmes and inspect L3/L4 source/build layout.
- [x] Inspect MASDojo architecture, curriculum, task authoring, tests, and local mode.
- [x] Inspect Native and Windows challenge references.
- [x] Record upstream commits and license boundaries.
- [ ] Run reproducible builds and test suites locally.
- [ ] Audit MASDojo container, grader, secret, and network isolation boundaries.

## 阶段 1：仓库与可复现基线

- [x] Create GitHub repository `07xh/ArmorLab-X`.
- [x] Import the initial scaffold.
- [ ] Tag `v0.1.0-audit` after the initial repository review.
- [ ] Add pinned upstream references (submodules or scripted downloads, not copied source blobs).
- [ ] Add checksums and source/license manifest for downloaded challenge artifacts.
- [ ] Write one-command environment checks for Windows + WSL2 + Android SDK.

## 阶段 2：首个 Android 黑盒实验

- [ ] Use official OWASP UnCrackable L3 APK as the first target.
- [ ] Record APK SHA-256, package metadata, signing certificate, ABI and permissions.
- [ ] Generate AI-assisted inventory and authorization/protection evidence report.
- [ ] Run the same experiment on a clean emulator and a controlled instrumentation environment.
- [ ] Store observations separately from solution notes; preserve a spoiler-free learner path.

## 阶段 3：LicenseLab v0.1

- [x] Define local-only API contract and synthetic test accounts.
- [x] Implement server-authoritative seat allocation with SQLite write transactions.
- [x] Implement Ed25519 device-key proof of possession and one-time challenges.
- [x] Implement EdDSA-signed offline license leases with device-key binding.
- [x] Implement renewal, client-initiated deactivation and administrator revocation.
- [x] Add deterministic tests for enrollment, replay, bad signatures, seat limits, concurrency, renewal, deactivation and token tampering.
- [x] Define 12 machine-readable LicenseLab learning levels with prerequisite DAG and evidence criteria.
- [x] Write 12 independent Chinese LicenseLab chapter guides with steps, acceptance checks and evidence lists.
- [x] Split the 30 upstream MASDojo tasks into 11 linked Chinese chapter guides.
- [x] Add Chinese curriculum indexes and link chapters from the repository homepage.
- [x] Add a standard-library curriculum validator to CI.
- [ ] Add Android Keystore-backed Kotlin client.
- [ ] Add Windows CNG / DPAPI-backed .NET client.
- [ ] Add hardened/vulnerable target variants and differential tests.

## 阶段 4：Native 与 Windows 扩展

- [ ] Add Android JNI/ELF/ARM64 challenge levels.
- [ ] Add Windows .NET and native PE/x64 targets.
- [ ] Add a Windows runner adapter and evidence capture.
- [ ] Add Trace Diff and cross-run normalization.

## 阶段 5：AI 辅助分析工作流

- [ ] Automate APK/PE/ELF inventory and bulk string/symbol search.
- [ ] Import JADX/Ghidra reports and build function/call-graph indexes.
- [ ] Add evidence-linked AI summaries and uncertainty labels.
- [ ] Generate test plans and scripts; require local grader evidence before marking findings verified.

## 阶段 6：统一 NetworkLab 与网络靶场接入

- [x] 将 NetworkLab 纳入 ArmorLab-X 第三条课程主线，建立 10 章课程和前置依赖图。
- [x] 增加 NetworkLab 架构决策和统一平台架构说明。
- [x] 建立唯一上游靶场清单 labs/catalog.toml，明确 candidate / audited / verified / reference-only / deferred 状态。
- [x] 固定 OWASP Juice Shop v20.5.0 上游 tag 对应 commit；记录 MIT 许可证。
- [x] 审查 Knossos 的端口发布、Docker Socket、控制面板密钥和镜像固定脚本问题。
- [x] 审查 StratoCyberLab 的 Docker Socket 与 GPL-2.0 边界。
- [x] 暂存只绑定 127.0.0.1、使用 internal bridge、移除 capabilities 并限制资源的 Juice Shop Compose 配置。
- [x] 建立 catalog-gated Network Runner CLI；candidate 或 digest 未固定目标必须被拒绝启动。
- [x] 增加 NetworkLab 课程、靶场清单和 Runner 单元测试的 CI 工作流。
- [ ] 获取 Juice Shop v20.5.0 OCI 镜像 sha256 digest，并使 Compose image 使用 digest 引用。
- [ ] 在 Windows + Docker Desktop 上完成启动、健康检查、访问、停止和 reset 验收。
- [ ] 保存容器、网络、端口、镜像 digest 和运行日志证据；通过后再将 Juice Shop 标记为 verified。
- [ ] 基于已审查目标增加网络服务枚举与流量分析靶场。
- [ ] 实现 Network Runner 的证据采集和统一学习 UI 接口。
- [ ] 评估 Linux/Windows VM 与 Active Directory 适配器；GOAD 继续等待资源条件。
