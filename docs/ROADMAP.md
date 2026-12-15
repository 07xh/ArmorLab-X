# ArmorLab-X 开发路线图

## 阶段 0：上游项目审查

- [x] 识别 OWASP MAS Crackmes，检查 L3 / L4 源码与构建布局。
- [x] 审查 MASDojo 架构、课程、题目编写、测试和本地模式。
- [x] 审查 Native 与 Windows 训练项目候选。
- [x] 记录上游提交版本与许可证边界。
- [ ] 完成可复现构建与上游测试套件。
- [ ] 审查 MASDojo 容器、评分器、密钥和网络隔离边界。

## 阶段 1：仓库与可复现基线

- [x] 创建 GitHub 仓库 07xh/ArmorLab-X。
- [x] 建立初始项目骨架。
- [ ] 完成初始审查后标记 v0.1.0-audit。
- [ ] 添加固定版本的上游引用（submodule 或脚本下载，不直接混入未审查源码）。
- [ ] 为下载的训练制品添加 SHA-256 与来源 / 许可证清单。
- [ ] 增加 Windows、WSL2 和 Android SDK 的一键环境检查。

## 阶段 2：首个 Android 黑盒实验

- [ ] 使用 OWASP UnCrackable L3 官方 APK 作为首个分析目标。
- [ ] 记录 APK SHA-256、包元数据、签名证书、ABI 和权限。
- [ ] 生成 AI 辅助的样本清单及授权 / 保护机制证据报告。
- [ ] 在干净模拟器与受控插桩环境中重复同一实验。
- [ ] 将观察记录与解题笔记分开，保留无剧透学习路径。

## 阶段 3：LicenseLab v0.1

### 服务端与课程

- [x] 定义仅本地运行的 API 协议与合成测试账号。
- [x] 使用 SQLite 写事务实现服务端权威席位分配。
- [x] 实现 Ed25519 设备密钥持有证明与一次性挑战。
- [x] 实现绑定设备公钥的 EdDSA 离线许可证租约。
- [x] 实现续期、设备主动停用和管理员撤销。
- [x] 为登记、重放、错误签名、席位限制、并发、续期、停用和 Token 篡改添加测试。
- [x] 定义 12 个带前置依赖图和证据标准的 LicenseLab 学习等级。
- [x] 编写 12 份独立中文 LicenseLab 章节讲义。
- [x] 将 MASDojo 上游 30 道任务拆分为 11 章中文讲义。
- [x] 建立中文课程索引并从仓库首页链接。
- [x] 将课程结构检查接入 CI。

### Android 客户端

- [x] 建立 Kotlin / Jetpack Compose Android 客户端首版。
- [x] 对接设备登记、一次性挑战签名、续期和设备停用 API。
- [x] 实现固定服务端 Ed25519 公钥、EdDSA JWT 与离线租约验证。
- [x] 使用 Android Keystore AES-GCM 密钥包装软件生成的 Ed25519 设备私钥与离线许可证。
- [x] 增加 10 项 JVM 协议和离线验签测试（2 项协议测试 + 8 项 JWT / 租约验签测试）。
- [x] Debug APK 构建与 JVM 测试 CI 通过，已生成 APK 构建产物（2026-12-15，保留 7 天）。
- [x] 预留 Kotlin JNI 桥接声明；尚未打包 Native 二进制。
- [ ] 在 Android 模拟器与真实设备完成 Keystore 加密存储、恢复和端到端验收。
- [ ] 评估 Android Keystore / StrongBox 原生 Ed25519 支持边界；当前方案不是硬件不可导出的 Ed25519 私钥。
- [ ] 增加 JNI / NDK ARM64 Native Probe 与对应证据采集。

### Windows 客户端与双版本靶机

- [ ] 增加 Windows CNG / DPAPI .NET 客户端。
- [ ] 增加 Hardened / Vulnerable 靶机版本及差分测试。

## 阶段 4：Native 与 Windows 扩展

- [ ] 增加 Android JNI / ELF / ARM64 训练章节与靶机。
- [ ] 增加 Windows .NET 与 Native PE / x64 靶机。
- [ ] 增加 Windows Runner 适配器与证据采集。
- [ ] 增加 Trace Diff 与跨次运行归一化。

## 阶段 5：AI 辅助分析工作流

- [ ] 自动化 APK / PE / ELF 清单、字符串和符号批量检索。
- [ ] 导入 JADX / Ghidra 报告，建立函数与调用图索引。
- [ ] 增加带证据引用和不确定性标签的 AI 分析摘要。
- [ ] 生成测试计划和脚本；只有本地靶场验收证据通过后，才允许标记为已验证。
