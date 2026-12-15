# Windows LicenseLab 靶机

**状态：规划中，尚未提供可构建的 Windows 客户端。**

## 计划范围

- .NET 客户端及授权状态管理。
- Windows CNG / DPAPI 设备密钥保护。
- Native PE / C++ 组件，用于托管层与原生层授权边界实验。
- 与本地 LicenseLab 服务端进行登记、离线许可证验签、续期和撤销。
- Hardened 与 Vulnerable 两种本地实验构建。

## 实现约束

- 只连接本地或明确配置的实验服务端。
- 仅使用合成账号、测试许可证和实验密钥。
- 服务端签名私钥不得进入客户端制品。
- 未完成构建、签名和 Windows 运行验收前，不标记为已实现。

## 关联资料

- [LicenseLab 课程](../../../curriculum/licenselab/README.md)
- [授权协议](../../../docs/LICENSLAB-PROTOCOL.md)
- [服务端实现](../../../server/license-lab/README.md)
