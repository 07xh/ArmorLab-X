# LicenseLab 本地授权服务

这是 ArmorLab-X 的第一个可运行原创组件：一个仅使用合成账号、合成设备密钥和本地数据库的授权服务。它不是生产授权 SaaS，也不连接任何第三方授权平台。

## v0.1 已实现

- Ed25519 设备密钥登记与持有证明（Proof of Possession）。
- 一次性、有有效期的随机挑战，防止简单重放。
- 服务端事务性设备席位限制。
- 服务端 Ed25519 签名的离线许可证（JWT / EdDSA）。
- 许可证绑定设备公钥 SHA-256 摘要。
- 在线续期、设备主动停用和管理员撤销。
- 可配置离线许可证有效期，默认 1 小时，最大 72 小时。
- SQLite WAL、外键和 `BEGIN IMMEDIATE` 事务，保护并发登记时的席位上限。
- 本地回环地址默认监听；私钥、数据库和环境文件不进入 Git。

## 环境要求

- Python 3.11+
- Windows PowerShell、macOS 或 Linux 均可
- 不需要 Android SDK，也不需要 Docker

## 本地启动

在仓库根目录执行：

```powershell
cd server/license-lab
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

打开 `.env`，把 `ARMORLAB_DEMO_ACTIVATION_CODE` 和 `ARMORLAB_ADMIN_KEY` 换成随机长字符串。PowerShell 可用以下命令生成：

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

启动服务：

```powershell
python -m licenselab
```

服务默认只监听 `127.0.0.1:8765`，且 v0.1 强制拒绝非回环监听地址，避免误暴露到局域网或公网。接口文档位于本机 `/docs`，健康检查为 `/healthz`。首次启动会在 `.data/` 中生成本地 Ed25519 测试私钥和 SQLite 数据库。**不要把这些文件提交到 Git，也不要将这套开发密钥用于真实软件。**

Linux / WSL2 启动方式：

```bash
cd server/license-lab
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[test]"
cp .env.example .env
# 编辑 .env 后：
python -m licenselab
```

## 端到端演示客户端

安装依赖并启动服务后，在另一个终端（同样位于 `server/license-lab` 目录）执行：

```powershell
python examples/demo_client.py enroll
python examples/demo_client.py renew
python examples/demo_client.py deactivate
```

演示客户端会在本地 `.data/demo-device-ed25519.key` 保存实验设备私钥，私钥不会发送到服务端。它只用于本地学习，不是 Android Keystore / Windows CNG 的替代品。演示脚本通过本机回环地址取得服务端公钥并验证返回租约；不要把这种本地信任方式照搬到不可信网络。

## 核心接口

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/healthz` | 健康检查 |
| GET | `/v1/keys/current` | 获取许可证验签公钥及 key ID |
| POST | `/v1/challenges` | 创建 enroll / renew / deactivate 一次性挑战 |
| POST | `/v1/devices/enroll` | 验证激活码和设备私钥持有证明，分配席位 |
| POST | `/v1/licenses/renew` | 验证设备签名并续发离线许可证 |
| POST | `/v1/devices/deactivate` | 设备持有者主动停用设备 |
| POST | `/v1/admin/devices/{device_id}/revoke` | 使用本地管理员密钥撤销设备 |

完整请求字段、签名消息和错误码见 [LicenseLab 协议说明](../../docs/LICENSLAB-PROTOCOL.md)。

## 安全模型与限制

1. **设备身份以公钥为主。** 服务端用设备公钥摘要派生稳定的实验设备 ID。硬件指纹只能作为诊断信号，不作为唯一身份凭据。
2. **私钥不离开客户端。** 客户端用设备私钥签署一次性挑战；服务端只保存设备公钥。
3. **席位由服务端裁决。** 并发登记通过数据库写事务串行化，必须保持 `active_devices <= seat_limit`。
4. **许可证由服务端签名。** 客户端只需要固定可信的服务端公钥，不应包含服务端签名私钥。不能在不可信网络上无条件信任首次下载的公钥。
5. **离线撤销存在边界。** 已签发的离线许可证在到期前无法被完全离线的客户端即时获知撤销；v0.1 通过短租约限制最长暴露窗口。
6. **开发环境密钥不是生产密钥。** 当前自动生成密钥仅用于本地实验；生产模式下若私钥文件不存在，服务会拒绝自动创建。
7. **管理员撤销接口只在配置管理员密钥时启用。** 该密钥仅供本机实验管理，不是完整的生产管理员认证方案。

## 测试

```bash
python -m pytest -q
```

测试覆盖设备登记、签名许可证验签、挑战重放、错误签名、席位限制、并发席位竞争、续期、停用和 Token 篡改。

## 当前不包含

- Android / Windows 客户端。
- 真正的硬件安全区 / TPM / Android Keystore 集成。
- 设备密钥迁移与密钥轮换 UX。
- 生产级账号认证、管理员 RBAC、审计日志和密钥轮换服务。
- 在线撤销状态的实时推送。
