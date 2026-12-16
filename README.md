# ArmorLab-X

**AI 辅助的统一安全实战学习平台，覆盖 Android、Windows、网络与系统安全。**

ArmorLab-X 面向个人学习、研究和自建靶场。平台优先复用经过审查的开源课程和靶场，通过统一课程目录、Runner 适配器、AI 辅助分析、证据链和实验报告组织学习。AI 优先承担文件初筛、反编译解释、调用链整理、协议分析、测试生成和证据报告；学习者负责工具操作、受控实验和关键结论核验。

> **当前状态（2026-12-16）：** LicenseLab Python 本地授权服务 v0.1 已实现并通过 18 项自动化测试；MASDojo Android 课程为 11 章 / 30 题；LicenseLab 自研课程为 12 章；新增 NetworkLab 课程设计为 10 章。Network Runner CLI 骨架已建立；当前所有候选靶场均因 digest 或运行验收未完成而被 Runner 拒绝启动。统一学习 UI 和宿主机实测仍在开发。课程讲义建立不等于靶场已经可运行。

## 项目方向

- **Android 安全与逆向：** APK、DEX、Kotlin/Java、JNI、ELF、ARM64、Frida、移动端存储与网络。
- **Windows 安全与逆向：** .NET、PE、x64、Native、DLL、设备密钥和授权机制。
- **网络渗透测试：** 网络基础、资产发现、服务识别、流量分析、Web、网络服务和内网分段。
- **系统安全：** Linux / Windows 主机配置、权限、服务、日志和加固。
- **授权系统工程：** 在线激活、设备登记、席位限制、离线签名许可证、续期、撤销和完整性校验。

## 实验边界

- 只使用本地自建靶机、合成账号、合成密钥和明确授权的实验目标。
- 不测试第三方生产授权服务，不使用真实客户数据或生产许可证。
- Hook、补丁、重打包和授权状态实验仅针对自有或明确授权的实验对象。
- 网络扫描、服务探测和漏洞验证仅针对实验清单指定的隔离网段。
- 漏洞目标默认只绑定本机回环地址，默认不允许公网出站。
- 不把客户端本地状态修改描述为服务端授权已改变。
- AI Mentor 不直接获得任意 shell、Docker API 或网络攻击执行权限。

## 课程体系

ArmorLab-X 采用三条课程主线。每章有独立讲义、前置依赖、操作步骤、验收条件和证据清单。

### A. MASDojo｜Android 安全课程

**11 章 / 30 道上游任务**，覆盖环境、APK 静态分析、Frida、RASP、存储、密码学、组件权限、网络、后端 API、隐私与综合挑战。

[打开 MASDojo 课程目录](curriculum/masdojo/README.md)

> 这 30 题来自固定审查版本的上游课程中文讲义，不代表题目已全部集成进 ArmorLab-X 或通过本仓库 Runner 验收。

### B. LicenseLab｜原创授权系统课程

**12 章 / 12 个学习等级**，覆盖授权架构、本地门控、混淆、设备密钥、Nonce、防重放、离线许可证、席位控制、完整性、JNI/Native、Trace、Windows 与跨平台综合分析。

[打开 LicenseLab 课程目录](curriculum/licenselab/README.md)

### C. NetworkLab｜网络与系统安全课程

**10 章课程设计**，覆盖实验隔离、网络基础、资产发现、流量分析、Web 应用、网络服务、Linux、Windows、网络分段和安全报告。

[打开 NetworkLab 课程目录](curriculum/network/README.md)

> 当前 NetworkLab 为课程设计阶段；Juice Shop、Knossos 等靶场尚未完成固定版本、镜像 digest、Runner 安全审查和实际运行验收。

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

~~~powershell
cd server/license-lab
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
Copy-Item .env.example .env
~~~

编辑 .env，设置随机的 ARMORLAB_DEMO_ACTIVATION_CODE 和 ARMORLAB_ADMIN_KEY，再启动：

~~~powershell
python -m licenselab
~~~

服务默认地址为 http://127.0.0.1:8765；接口文档为 /docs。私钥、数据库和设备密钥只保存在本地 .data/，不要提交到 Git。

## 仓库结构

~~~text
ArmorLab-X/
├── apps/
│   ├── android/license-lab/       # Android 客户端（待开发）
│   └── windows/license-lab/       # Windows 客户端（待开发）
├── server/license-lab/            # Python 本地授权服务 v0.1
├── runner/
│   ├── android/                   # Android Runner（待开发）
│   ├── windows/                   # Windows Runner（待开发）
│   └── network/                   # Network Runner CLI 与适配器
├── labs/
│   ├── README.md                  # 靶场目录规则
│   └── catalog.toml               # 唯一上游靶场清单
│   └── compose/juice-shop/        # 本地隔离 Compose 配置
├── curriculum/
│   ├── masdojo/modules/           # Android 上游课程
│   ├── licenselab/chapters/       # 原创授权课程
│   └── network/chapters/          # 网络与系统安全课程
├── docs/                          # 架构、协议、审查和路线图
├── scripts/                       # 课程与仓库检查
└── evidence/                      # 统一实验记录模板
~~~

## 证据标准

每项实验至少记录：实验对象、版本与 SHA-256、工具版本、系统与网络环境、授权范围、操作步骤、原始日志、预期结果、实际结果和限制条件。

结论统一标记：

- OBSERVED：已由源码、运行日志或可重复测试直接观察。
- INFERRED：有证据支持但尚未直接验证。
- UNKNOWN：当前信息不足，不能下结论。

## 当前进度

| 项目 | 状态 |
|---|---|
| LicenseLab Python 服务端 v0.1 | 已实现 |
| LicenseLab 自动化测试 | 18 项通过 |
| MASDojo 中文课程 | 11 章 / 30 题 |
| LicenseLab 原创课程 | 12 章已建立 |
| NetworkLab 课程 | 10 章讲义已建立，Runner 待开发 |
| NetworkLab 靶场目录 | 候选清单已建立，均未通过运行验收 |
| Android Kotlin / JNI 客户端 | 待开发 |
| Windows .NET / Native 客户端 | 待开发 |
| Hardened / Vulnerable 双版本靶机 | 待开发 |
| Android / Windows Runner | 待开发 |
| Network Runner | CLI 骨架已建立；未 verified 目标全部阻断 |

## 重要文档

- [课程中心](curriculum/README.md)
- [架构设计](docs/ARCHITECTURE.md)
- [网络靶场架构](docs/NETWORK-LAB-ARCHITECTURE.md)
- [靶场目录](labs/README.md)
- [LicenseLab 协议与威胁模型](docs/LICENSLAB-PROTOCOL.md)
- [项目路线图](docs/ROADMAP.md)
- [上游项目与许可证审查](docs/UPSTREAMS.md)
- [自动化测试](https://github.com/07xh/ArmorLab-X/actions)

## 上游项目与许可证

- MASDojo：Android 训练平台参考，Apache-2.0。
- OWASP MAS Crackmes：Android 逆向目标，保留 LGPL-3.0 边界。
- OWASP Juice Shop：v20.5.0 上游 commit 已固定；OCI digest 和 Windows 运行验收待完成，仍为 candidate。
- Knossos：多网段靶场候选，MIT，待完整安全审查。
- Labtainers：网络与系统实验参考；框架公有领域，具体实验含第三方许可。
- StratoCyberLab：GPL-2.0，作为架构参考，不直接合并其源码。
- GOAD：GPL-3.0，因当前硬件资源限制暂缓。

上游代码、题目和许可证不会在未审查的情况下直接复制或混合。详细来源以仓库审查记录为准。
