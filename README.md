# ArmorLab-X

**AI 辅助的 Android + Windows 逆向分析与授权安全实验室。**

ArmorLab-X 面向个人学习、研究和自建靶场，重点研究软件授权机制的实现、客户端保护在运行时的表现，以及如何设计更可靠的授权系统。AI 优先承担文件初筛、反编译解释、调用链整理、算法识别、测试生成和证据报告；学习者重点负责工具操作、受控实验和关键结论核验。

> **当前状态（2026-12-15）：** LicenseLab Python 本地授权服务 v0.1 已实现并通过 18 项自动化测试；Android Kotlin / Compose 首版 Debug APK 已通过 CI，10 项 JVM 协议与离线验签测试全部通过；模拟器 / 真机端到端验收待完成。课程讲义分为 MASDojo 上游 30 题 / 11 章，以及 ArmorLab 自研 LicenseLab 12 章。Windows .NET / Native 客户端、Runner 和双版本靶机仍在开发中。

## 项目目标

- 覆盖 Android（Kotlin / Java、JNI、ELF、ARM64）与 Windows（.NET、PE、x64、Native）。
- 研究在线激活、设备登记、授权席位、离线签名许可证、续期、撤销和完整性校验。
- 优先复用经过审查的成熟上游项目，保留来源、许可证和版本边界。
- 通过可重复实验验证结论，不把推断写成事实。

## 实验边界

- 只使用本地自建靶机、合成账号、合成密钥和模拟服务端。
- 不测试第三方生产授权服务，不使用真实客户数据或生产许可证。
- Hook、补丁、重打包和授权状态实验仅针对自有或明确授权的实验对象。
- 不把客户端本地状态修改描述为服务端授权已改变。

## 课程章节

ArmorLab-X 提供两条独立课程线。每章均有独立讲义文件，包含学习目标、前置条件、操作步骤、验收要求和证据清单。

### A. MASDojo 上游 Android 安全课程

**11 章 / 30 道任务**，覆盖实验环境、APK 静态分析、Frida、RASP、存储、密码学、组件权限、网络、后端 API、隐私和综合挑战。

| 章节 | 主题 | 任务 |
|---|---|---:|
| [第 01 章](curriculum/masdojo/modules/01-environment-and-apk.md) | 实验环境与 APK 初识 | 01–02 |
| [第 02 章](curriculum/masdojo/modules/02-static-analysis-and-strings.md) | 静态逆向、接口与字符串分析 | 03–05 |
| [第 03 章](curriculum/masdojo/modules/03-frida-runtime.md) | Frida 动态分析与运行时逻辑 | 06–07 |
| [第 04 章](curriculum/masdojo/modules/04-rasp-and-integrity.md) | RASP、设备环境与完整性检测 | 08–14 |
| [第 05 章](curriculum/masdojo/modules/05-local-storage-and-secrets.md) | 本地存储与敏感信息 | 15–17 |
| [第 06 章](curriculum/masdojo/modules/06-cryptography-and-key-recovery.md) | 密码学与密钥恢复 | 18–19 |
| [第 07 章](curriculum/masdojo/modules/07-android-components-and-permissions.md) | Android 组件、导出边界与权限 | 20–23 |
| [第 08 章](curriculum/masdojo/modules/08-network-and-certificate-validation.md) | 网络通信与证书校验 | 24–26 |
| [第 09 章](curriculum/masdojo/modules/09-backend-api-and-authentication.md) | 后端 API 与身份认证 | 27–28 |
| [第 10 章](curriculum/masdojo/modules/10-privacy-and-third-party-sdks.md) | 隐私与第三方 SDK 数据流 | 29 |
| [第 11 章](curriculum/masdojo/modules/11-integrated-challenge.md) | 全链路综合实战 | 30 |

[打开 MASDojo 课程目录](curriculum/masdojo/README.md)

> 这 30 题来自 MASDojo 固定审查版本，是上游课程中文讲义，不代表题目已全部集成进 ArmorLab-X 或通过本仓库 Runner 验收。

### B. LicenseLab 原创授权系统课程

**12 章 / 12 个学习等级**，从授权架构侦察、本地门控、字符串混淆、设备密钥、Nonce、防重放、离线许可证、席位控制，逐步进入完整性、JNI / Native、Trace、Windows 和跨平台综合分析。

[打开 LicenseLab 12 章课程与操作讲义](curriculum/licenselab/README.md)

## LicenseLab v0.1 当前实现

- Ed25519 设备公钥登记与私钥持有证明。
- 一次性、有有效期的随机挑战。
- SQLite 事务性设备席位限制与并发测试。
- EdDSA 签名的离线许可证，绑定设备公钥摘要。
- 在线续期、设备主动停用和管理员撤销。
- 本地 Python 演示客户端与 FastAPI 接口。
- 生产模式缺失签名私钥时拒绝自动创建；服务强制只绑定回环地址。

### 本地启动

环境要求：Python 3.11+。

```powershell
cd server/license-lab
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

编辑 `.env`，设置随机的 `ARMORLAB_DEMO_ACTIVATION_CODE` 和 `ARMORLAB_ADMIN_KEY`，再启动：

```powershell
python -m licenselab
```

另开终端运行：

```powershell
python examples/demo_client.py enroll
python examples/demo_client.py renew
python -m pytest -q
```

服务默认地址：`http://127.0.0.1:8765`；接口文档：`/docs`。私钥、数据库和设备密钥只保存在本地 `.data/`，不要提交到 Git。

## 仓库结构

```text
ArmorLab-X/
├── apps/
│   ├── android/license-lab/       # Android Kotlin / Compose 客户端 v0.1
│   └── windows/license-lab/       # Windows 客户端（待开发）
├── server/license-lab/            # Python 本地授权服务 v0.1
├── runner/
│   ├── android/                   # Android 实验 Runner（待开发）
│   └── windows/                   # Windows 实验 Runner（待开发）
├── curriculum/
│   ├── masdojo/modules/           # 上游课程 11 章讲义
│   └── licenselab/chapters/       # 自研授权课程 12 章讲义
├── docs/                          # 架构、协议、审查和路线图
├── scripts/                       # 检查与自动化脚本
└── evidence/                      # 实验记录模板
```

## 证据标准

每项实验至少记录：样本 SHA-256、版本、工具版本、系统与设备环境、命令、原始日志、预期结果、实际结果和限制条件。

结论统一标记：

- `OBSERVED`：已由源码、运行日志或可重复测试直接观察。
- `INFERRED`：有证据支持但尚未直接验证。
- `UNKNOWN`：当前信息不足，不能下结论。

## 当前进度

| 项目 | 状态 |
|---|---|
| LicenseLab Python 服务端 v0.1 | 已实现 |
| LicenseLab 自动化测试 | 18 项通过 |
| MASDojo 中文课程拆分 | 11 章 / 30 题 |
| LicenseLab 原创课程讲义 | 12 章已建立 |
| Android Kotlin / Compose 客户端 | Debug APK 构建通过；10 项 JVM 测试通过；模拟器 / 真机验收待完成 |
| Windows .NET / Native 客户端 | 待开发 |
| Hardened / Vulnerable 双版本靶机 | 待开发 |
| Android / Windows Runner | 待开发 |

## 重要文档

- [课程中心](curriculum/README.md)
- [架构设计](docs/ARCHITECTURE.md)
- [LicenseLab 协议与威胁模型](docs/LICENSLAB-PROTOCOL.md)
- [LicenseLab 服务端使用说明](server/license-lab/README.md)
- [项目路线图](docs/ROADMAP.md)
- [自动化测试](https://github.com/07xh/ArmorLab-X/actions)
- [Android LicenseLab Debug APK 构建记录与下载（保留 7 天）](https://github.com/07xh/ArmorLab-X/actions/runs/49540233869)

## 上游项目与许可证

- [MASDojo](https://github.com/rayhanhanaputra/MASDojo)：Android 训练平台参考。
- [OWASP MAS Crackmes](https://github.com/OWASP/mas-crackmes)：Android 逆向训练目标，保留 LGPL-3.0 边界。
- [N4TIVE](https://github.com/0xCD4/N4TIVE)：Native 训练参考，遵守 CC BY-NC 4.0。
- [My-Simple-Crackme](https://github.com/hovewoof/My-Simple-Crackme)：Windows Native 参考项目。

上游代码、题目和许可证不会在未审查的情况下直接复制或混合。详细来源以仓库审查记录为准。
