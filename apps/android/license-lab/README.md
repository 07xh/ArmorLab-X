# Android LicenseLab 靶机

**当前状态：Kotlin / Jetpack Compose 首版 Debug APK 已通过 CI；真实设备端到端验收待完成。**

本项目只连接 ArmorLab-X 自建 LicenseLab 服务端，使用合成激活码、测试设备密钥和本地模拟服务。它不用于连接第三方软件或生产授权平台。

## 首版功能

- Jetpack Compose 实验界面与本地服务地址配置。
- Ed25519 设备身份生成、公钥摘要和稳定设备 ID。
- Android Keystore AES-256-GCM 包装密钥，用于加密保存 Ed25519 私钥与离线许可证。
- 与 LicenseLab v0.1 协议一致的一次性挑战和设备签名证明。
- 设备激活、在线续期、设备停用。
- 使用固定服务端 Ed25519 公钥验证 EdDSA JWT。
- 验证 issuer、audience、设备公钥摘要、租约时间边界、租约版本和必需 Claim。
- 本地离线许可证验签，不访问网络。

## 密钥存储边界

Android 平台文档列出的 Android Keystore 非对称密钥生成示例包含 EC / secp256r1；为保持服务端 v0.1 的 Ed25519 协议兼容，本首版采用以下方案：

1. 使用 Bouncy Castle 在应用进程中生成 Ed25519 设备密钥对。
2. 使用 Android Keystore 中的 AES-GCM 密钥加密保存 Ed25519 私钥。
3. 签名时在应用进程内解密私钥，完成签名后清理临时字节数组。
4. 设备公钥以 Base64URL 形式发送给服务端，私钥不发送。

**这不是硬件不可导出的 Ed25519 私钥。** AES 包装密钥是否由安全硬件保护取决于具体设备；签名时私钥明文会短暂存在于应用进程内存。不要把本首版包装方案描述成 StrongBox / TEE 原生 Ed25519 签名。

## 构建环境

- Android Studio（支持 AGP 8.7.3）
- JDK 17
- Gradle 8.9
- Android SDK Platform 35
- 最低 Android API 26

在 Android Studio 中打开本目录，等待 Gradle Sync 后运行应用的 Debug 配置。仓库已包含 Gradle 8.9 Wrapper，无需预先安装 Gradle。

也可以在本目录执行。

Windows PowerShell：

~~~powershell
.\\gradlew.bat --version
.\\gradlew.bat --no-daemon :app:assembleDebug :app:testDebugUnitTest
~~~

macOS / Linux：

~~~bash
./gradlew --version
./gradlew --no-daemon :app:assembleDebug :app:testDebugUnitTest
~~~

Debug APK 输出位置：

~~~text
app/build/outputs/apk/debug/app-debug.apk
~~~

CI 会自动构建 Debug APK 并运行 JVM 单元测试；构建产物保留 7 天。

## 启动本地服务端

先按 [LicenseLab 服务端说明](../../../server/license-lab/README.md) 启动 Python 服务：

~~~powershell
cd server/license-lab
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
Copy-Item .env.example .env
~~~

在 .env 设置本地合成激活码和管理员密钥后启动：

~~~powershell
python -m licenselab
~~~

服务默认仅监听 127.0.0.1:8765。

## Android 模拟器连接

Android Emulator 访问宿主机回环服务时，在 App 的“本地服务地址”填写：

~~~text
http://10.0.2.2:8765
~~~

真机通过 USB 调试时，可使用 ADB 反向端口映射：

~~~bash
adb reverse tcp:8765 tcp:8765
~~~

然后在 App 中填写：

~~~text
http://127.0.0.1:8765
~~~

Debug 构建才允许本地 HTTP；Release Manifest 默认关闭明文流量。客户端还会将可配置服务地址限制在 127.0.0.1、localhost、::1 和 Android Emulator 宿主地址 10.0.2.2，避免把激活码发送到任意网络主机。

## 固定服务端公钥

客户端不会自动信任 /v1/keys/current 或激活响应中返回的公钥。必须先通过可信的本机终端取得公钥，再手动固定：

~~~powershell
Invoke-RestMethod http://127.0.0.1:8765/v1/keys/current | ConvertTo-Json
~~~

将返回内容中的以下字段复制到 App：

- public_key_b64 → 固定服务端 Ed25519 公钥
- issuer → 许可证 issuer
- audience → 许可证 audience

key_id 应等于固定公钥 SHA-256 十六进制摘要的前 16 个字符。客户端在激活和续期时还会检查服务端响应中的公钥回显是否与固定值完全一致。

## 首次实验步骤

1. 启动本地 Python LicenseLab 服务端。
2. 在 App 中设置模拟器 / 真机服务地址。
3. 从本机服务端读取并固定 public_key_b64、issuer 和 audience。
4. 将 .env 中配置的本地合成激活码输入 App。
5. 点击“校验并保存配置”，再执行“设备激活”。
6. 查看设备 ID、公钥指纹、许可证 ID 和租约到期时间。
7. 点击“离线验签”，确认不访问网络也能验证本地许可证。
8. 点击“续期”，观察租约版本递增。
9. 如需测试停用，点击“停用设备”并在确认对话框中确认。

## 自动化测试

JVM 单元测试共 9 项，覆盖：

- 与 Python 服务端完全一致的设备签名规范化消息。
- 设备 ID 的 SHA-256 派生规则。
- 正确固定公钥下的 EdDSA JWT 验签。
- 签名篡改、错误设备绑定、错误 audience、过期租约、超长租约和错误固定公钥拒绝。

Android Keystore 的真实密钥生成、加密存储和恢复仍需在模拟器与真机上进行仪器化验收；JVM 单元测试不能代替设备验收。当前 CI 构建记录：[Android LicenseLab build #49538119616](https://github.com/07xh/ArmorLab-X/actions/runs/49539047387)。

## 尚未完成

- Android Keystore / StrongBox 原生 Ed25519 能力评估与硬件支持矩阵。
- JNI / NDK ARM64 授权模块（目前只预留接口，尚无 Native 二进制）。
- Hardened / Vulnerable 双版本靶机。
- Android 自动化 Runner、Logcat / Frida 证据采集。
- 模拟器与真机的完整端到端测试。
