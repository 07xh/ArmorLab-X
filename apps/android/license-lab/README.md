# Android LicenseLab 靶机

<badge></badge>

**状态：规划中，尚未提供可构建的 Android 客户端。**

## 计划范围

- Kotlin / Jetpack Compose 客户端界面。
- Android Keystore 设备密钥生成与签名。
- 与本地 LicenseLab 服务端进行设备登记、许可证获取和续期。
- JNI / NDK 原生授权逻辑实验模块。
- Hardened 与 Vulnerable 两种本地实验构建。

## 实现约束

- 仅连接本地或明确配置的实验服务端，不包含第三方生产授权地址。
- 只使用合成账号、合成激活码和测试密钥。
- 设备私钥不得上传服务端或写入普通日志。
- 未完成构建与模拟器验收前，不标记为已实现。

## 关联资料

- [LicenseLab 课程](../../../curriculum/licenselab/README.md)
- [授权协议](../../../docs/LICENSLAB-PROTOCOL.md)
- [服务端实现](../../../server/license-lab/README.md)
