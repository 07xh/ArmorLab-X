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
