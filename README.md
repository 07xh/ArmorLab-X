<div align="center">

# ArmorLab-X

**AI 辅助的 Android + Windows 逆向分析与授权安全实验室**

<p>
  <a href="https://github.com/07xh/ArmorLab-X/actions/workflows/licenselab-check.yml">
    <img src="https://github.com/07xh/ArmorLab-X/actions/workflows/licenselab-check.yml/badge.svg" alt="LicenseLab checks" />
  </a>
  <a href="https://github.com/07xh/ArmorLab-X/actions/workflows/scaffold-check.yml">
    <img src="https://github.com/07xh/ArmorLab-X/actions/workflows/scaffold-check.yml/badge.svg" alt="Scaffold validation" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="Apache 2.0 License" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/FastAPI-LicenseLab%20v0.1-009688?logo=fastapi&logoColor=white" alt="FastAPI LicenseLab v0.1" />
</p>

<p>
  <a href="#项目简介">项目简介</a> ·
  <a href="#课程体系">课程体系</a> ·
  <a href="#licenselab-v01-核心能力">LicenseLab 服务端</a> ·
  <a href="#技术架构与目录结构">目录结构</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#实验边界与证据标准">实验边界</a> ·
  <a href="#相关文档">相关文档</a>
</p>

</div>

---

## 项目简介

**ArmorLab-X** 面向个人学习、安全研究和自建受控靶场，聚焦于 **Android（Kotlin / Java、JNI、ELF、ARM64）** 与 **Windows（.NET、PE、x64、Native）** 平台的软件授权机制实现、客户端保护运行时表现，以及可靠授权系统的工程设计。

在工作分工上，AI 优先承担样本初筛、反编译代码解释、调用链整理、密码算法识别、测试用例生成与证据报告编排；学习者则专注于工具操作、受控实验执行与关键结论核验。

> **当前状态（2026-12-15）**：`LicenseLab` Python 本地授权服务 v0.1 已实现并通过 18 项自动化测试；课程讲义已建立 **MASDojo 上游 11 章 / 30 题** 与 **LicenseLab 原创 12 章** 两条独立路线。Android 与 Windows 原生客户端、自动化 Runner 以及双版本靶机（Vulnerable / Hardened）仍在开发中。

---

## 课程体系

ArmorLab-X 提供两条独立课程线，每章均配有独立讲义，包含学习目标、前置条件、实验步骤、验收要求和证据清单。

### A. MASDojo 上游 Android 安全课程（11 章 / 30 题）

| 章节 | 主题 | 任务编号 |
| :--- | :--- | :---: |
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

完整目录见 [MASDojo 课程目录](curriculum/masdojo/README.md)。

> **边界说明**：这 30 道题目整理自 MASDojo 固定审查版本，属于上游课程中文讲义，不代表题目已全部集成进 ArmorLab-X 或通过本仓库 Runner 验收。

### B. LicenseLab 原创授权系统课程（12 章 / 12 级）

从授权架构侦察、本地功能门控、字符串混淆、设备密钥绑定、请求签名与防重放、离线非对称许可证、席位一致性，循序渐进到运行时完整性校验、JNI/Native 密码学、Native Trace、Windows 双层授权及跨平台综合挑战。

完整目录与等级定义见 [LicenseLab 12 章课程讲义](curriculum/licenselab/README.md) 与 [levels.toml](curriculum/licenselab/levels.toml)。

---

## LicenseLab v0.1 核心能力

`server/license-lab` 提供了一个本地专用、基于 FastAPI + SQLite + Ed25519 的合成授权服务端原型：

- **非对称设备登记**：支持 Ed25519 设备公钥登记与私钥持有证明（Proof-of-Possession）。
- **防重放挑战机制**：签发一次性、带过期时间的随机 Nonce 挑战。
- **事务性席位控制**：基于 SQLite 事务实现设备席位上限控制，并包含并发测试覆盖。
- **离线签名许可证**：签发绑定设备公钥摘要的 EdDSA（JWT）离线许可证。
- **全生命周期管理**：支持在线续期、设备主动停用及管理员强制撤销。
- **默认安全约束**：生产模式缺失签名私钥时拒绝自动生成；服务端强制仅绑定回环地址（`127.0.0.1`）。

---

## 技术架构与目录结构

```mermaid
flowchart LR
    subgraph Curriculum["课程与证据体系"]
        M["MASDojo 上游课程\n(11 章 / 30 题)"]
        L["LicenseLab 原创课程\n(12 章 / levels.toml)"]
        E["证据报告模板\n(OBSERVED / INFERRED / UNKNOWN)"]
    end

    subgraph Runtime["受控实验环境 (本地回环)"]
        C["演示客户端 / 待开发客户端\n(demo_client.py · Android · Windows)"]
        S["LicenseLab 服务端 v0.1\n(FastAPI · Ed25519 · SQLite)"]
        R["实验 Runner\n(Android / Windows 待开发)"]
    end

    C <-->|"注册 / 挑战签名 / 续期 / 离线验签"| S
    R -.->|"自动化验收 (规划中)"| C
    Curriculum -.->|"指导实验与核验"| Runtime
```

```text
ArmorLab-X/
├── .github/workflows/
│   ├── licenselab-check.yml             # LicenseLab 服务端自动化测试
│   ├── scaffold-check.yml               # 仓库脚手架与课程结构校验
│   └── masdojo-upstream-acceptance.yml  # 上游 MASDojo 验收工作流
├── server/license-lab/                  # Python 本地授权服务 v0.1（已实现）
│   ├── src/licenselab/                  # FastAPI 应用、密码学与 SQLite 存储
│   ├── examples/demo_client.py          # 本地演示客户端
│   ├── tests/                           # 18 项自动化测试
│   ├── pyproject.toml                   # 依赖与 pytest 配置
│   └── .env.example                     # 环境变量示例
├── curriculum/
│   ├── masdojo/modules/                 # MASDojo 上游课程 11 章讲义
│   └── licenselab/chapters/             # LicenseLab 原创课程 12 章讲义
├── apps/
│   ├── android/license-lab/             # Android Kotlin / JNI 客户端（待开发）
│   └── windows/license-lab/             # Windows .NET / Native 客户端（待开发）
├── runner/
│   ├── android/                         # Android 实验 Runner（待开发）
│   └── windows/                         # Windows 实验 Runner（待开发）
├── scripts/
│   ├── check_scaffold.py                # 零依赖脚手架校验脚本
│   └── check_curriculum.py              # 课程目录与章节一致性校验
├── docs/                                # 架构、协议、审计、路线图与决策记录
├── evidence/templates/finding.md        # 标准化实验证据记录模板
└── third_party/                         # 上游隔离说明（不存放未审查源码）
```

---

## 快速开始

### 环境要求

- **Python 3.11+**

### 启动 LicenseLab 本地服务与测试

```powershell
cd server/license-lab
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

编辑 `.env`，设置随机的 `ARMORLAB_DEMO_ACTIVATION_CODE` 和 `ARMORLAB_ADMIN_KEY`，随后启动服务：

```powershell
python -m licenselab
```

另开终端运行演示客户端与测试套件：

```powershell
python examples/demo_client.py enroll
python examples/demo_client.py renew
python -m pytest -q
```

- 默认监听地址：`http://127.0.0.1:8765`
- OpenAPI 文档：`http://127.0.0.1:8765/docs`
- 私钥、SQLite 数据库与设备密钥仅保存在本地 `.data/` 目录，**切勿提交到 Git**。

### 仓库脚手架与课程校验

在仓库根目录运行（仅依赖 Python 标准库）：

```bash
python scripts/check_scaffold.py
python scripts/check_curriculum.py
```

---

## 项目进度

| 模块 | 当前状态 |
| :--- | :--- |
| LicenseLab Python 服务端 v0.1 | 已实现 |
| LicenseLab 自动化测试 | 18 项通过 |
| MASDojo 中文课程讲义 | 11 章 / 30 题已完成 |
| LicenseLab 原创课程讲义 | 12 章已建立 |
| Android Kotlin / JNI 客户端 | 待开发 |
| Windows .NET / Native 客户端 | 待开发 |
| Vulnerable / Hardened 双版本靶机 | 待开发 |
| Android / Windows 实验 Runner | 待开发 |

---

## 实验边界与证据标准

### 安全与合规边界

- 仅使用本地自建靶机、合成账号、合成密钥和模拟服务端。
- 严禁测试第三方生产授权服务，严禁使用真实客户数据或生产许可证。
- Hook、补丁、重打包与授权状态实验仅针对自有或明确授权的实验对象。
- 严禁将客户端本地状态修改表述为服务端授权状态已改变。

### 证据记录规范

每项实验至少记录：样本 SHA-256、版本、工具版本、系统与设备环境、执行命令、原始日志、预期结果、实际结果与限制条件（模板见 [evidence/templates/finding.md](evidence/templates/finding.md)）。

结论统一使用三档标记，不把推断写成事实：

- `OBSERVED`：已由源码、运行日志或可重复测试直接观察验证。
- `INFERRED`：有间接证据支持但尚未直接验证。
- `UNKNOWN`：当前信息不足，暂不下结论。

---

## 相关文档

- [课程中心](curriculum/README.md)
- [架构设计](docs/ARCHITECTURE.md)
- [LicenseLab 协议与威胁模型](docs/LICENSLAB-PROTOCOL.md)
- [LicenseLab 服务端说明](server/license-lab/README.md)
- [项目路线图](docs/ROADMAP.md)
- [构建计划](docs/BUILD-PLAN.md)
- [上游项目审查记录](docs/UPSTREAMS.md)
- [安全政策](SECURITY.md) · [贡献指南](CONTRIBUTING.md)

---

## 上游项目与开源协议

本项目主体代码基于 [Apache License 2.0](LICENSE) 开源。上游参考项目及其独立许可证边界详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)：

- [MASDojo](https://github.com/rayhanhanaputra/MASDojo)：Android 训练平台参考。
- [OWASP MAS Crackmes](https://github.com/OWASP/mas-crackmes)：Android 逆向训练目标，保留 LGPL-3.0 边界。
- [N4TIVE](https://github.com/0xCD4/N4TIVE)：Native 训练参考，遵守 CC BY-NC 4.0。
- [My-Simple-Crackme](https://github.com/hovewoof/My-Simple-Crackme)：Windows Native 参考项目。

上游代码、题目和许可证不会在未经审查的情况下直接复制或混合进入本仓库。
