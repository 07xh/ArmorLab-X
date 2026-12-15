# LicenseLab｜原创授权系统课程

LicenseLab 是 ArmorLab-X 自建的授权机制研究靶场，与 MASDojo 上游 Android 安全课程分开维护。课程面向 Android、Windows 和 Server，最终目标是从客户端入口追踪到设备密钥、签名协议、离线许可证、Native 校验和服务端席位判定。

> **诚实标记：** 12 章讲义已经建立；当前可直接运行的核心是 Python 本地授权服务 v0.1 和演示客户端。Android Kotlin / JNI 与 Windows .NET / Native 客户端、完整 Runner 和 Hardened / Vulnerable 双靶机仍在开发，不能把规划中的动态实验当成已完成。

## 章节目录

| 章节 | 主题 | 难度 | 当前可练习内容 |
|---|---|---:|---|
| [LL-01](chapters/LL-01-客户端与授权架构侦察.md) | 客户端与授权架构侦察 | 1 | 服务端 API、源码调用链、时序图 |
| [LL-02](chapters/LL-02-本地功能门控与-VIP-状态.md) | 本地功能门控与 VIP 状态 | 1 | 状态模型设计；等待双版本客户端 |
| [LL-03](chapters/LL-03-字符串混淆与授权配置恢复.md) | 字符串混淆与授权配置恢复 | 2 | 本地合成样本与 Python 复现 |
| [LL-04](chapters/LL-04-设备指纹与设备密钥绑定.md) | 设备指纹与设备密钥绑定 | 2 | Python demo、设备登记、公钥绑定 |
| [LL-05](chapters/LL-05-请求签名-Nonce-与重放防护.md) | 请求签名、Nonce 与重放防护 | 3 | 一次性挑战、签名与重放测试 |
| [LL-06](chapters/LL-06-离线许可证与非对称验签.md) | 离线许可证与非对称验签 | 3 | EdDSA 租约、Claim 和验签测试 |
| [LL-07](chapters/LL-07-授权席位与服务端一致性.md) | 授权席位与服务端一致性 | 4 | SQLite 事务、并发席位测试 |
| [LL-08](chapters/LL-08-完整性校验与运行时篡改检测.md) | 完整性校验与运行时篡改检测 | 4 | 本地样本哈希与协议边界 |
| [LL-09](chapters/LL-09-JNI-Native-授权函数与密码学.md) | JNI、Native 授权函数与密码学 | 4 | 等待 Android Native 靶机 |
| [LL-10](chapters/LL-10-Native-Trace-与暗桩差异分析.md) | Native Trace 与暗桩差异分析 | 5 | 等待 Trace Runner 与靶机 |
| [LL-11](chapters/LL-11-Windows-.NET-与-Native-双层授权.md) | Windows .NET 与 Native 双层授权 | 5 | 等待 Windows 客户端靶机 |
| [LL-12](chapters/LL-12-跨平台授权全链路综合挑战.md) | 跨平台授权全链路综合挑战 | 5 | 当前可先完成服务端协议审计 |

## 先运行可用实验环境

在仓库根目录执行：

```powershell
cd server/license-lab
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

编辑 `.env`，配置本地合成激活码和管理员密钥，然后启动：

```powershell
python -m licenselab
```

新开终端，在 `server/license-lab` 目录运行：

```powershell
python examples/demo_client.py enroll
python examples/demo_client.py renew
python examples/demo_client.py deactivate
python -m pytest -q
```

服务默认只绑定 `127.0.0.1:8765`。私钥、数据库和演示设备密钥位于本地 `.data/`，不得提交到 Git。

## 学习状态与验收规则

- **讲义已建立：** 章节文件、目标、操作步骤和证据要求已经写入仓库。
- **可练习：** 对应靶机或服务端功能已经存在，能够实际执行实验。
- **已验收：** 实验结果、证据和自动化测试均已通过。

每章报告必须区分 `OBSERVED`、`INFERRED`、`UNKNOWN`。不允许把“读过源码”写成“动态验证完成”，也不允许把客户端 UI 状态变化写成服务端授权成功。
