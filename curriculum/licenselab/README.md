# LicenseLab 课程

LicenseLab 是 ArmorLab-X 的原创授权机制靶场课程，与 MASDojo 的通用 Android 安全课程分开维护。

## 学习目标

从简单的客户端本地门控开始，逐步分析设备身份、挑战签名、离线许可证、服务端席位控制、完整性校验、JNI/Native 和跨平台 Trace。课程既研究客户端能被修改的部分，也验证哪些授权决策必须由服务端负责。

## 课程进度

当前 12 道课程均为 **规划中**。它们是后续 Android / Windows 靶机的验收规格，不代表相应客户端或题目已经实现。

| 编号 | 题目 | 难度 | 平台 |
|---|---|---:|---|
| LL-01 | 客户端与授权架构侦察 | 1 | Android / Windows |
| LL-02 | 本地功能门控与 VIP 状态 | 1 | Android / Windows |
| LL-03 | 字符串混淆与授权配置恢复 | 2 | Android / Windows |
| LL-04 | 设备指纹与设备密钥绑定 | 2 | Android / Windows |
| LL-05 | 请求签名、Nonce 与重放防护 | 3 | Android / Windows |
| LL-06 | 离线许可证与非对称验签 | 3 | Android / Windows |
| LL-07 | 授权席位与服务端一致性 | 4 | Android / Windows / Server |
| LL-08 | 完整性校验与运行时篡改检测 | 4 | Android / Windows |
| LL-09 | JNI、Native 授权函数与密码学 | 4 | Android |
| LL-10 | Native Trace 与暗桩差异分析 | 5 | Android / Windows |
| LL-11 | Windows .NET 与 Native 双层授权 | 5 | Windows |
| LL-12 | 跨平台授权全链路综合挑战 | 5 | Android / Windows / Server |

## 题目定义

机器可读任务定义位于 [levels.toml](levels.toml)。每道题都包含：

- 学习目标与平台范围；
- 难度和前置题目；
- 可验证的验收条件；
- 必须提交的证据类型；
- 当前实现状态。

## 版本规则

- **Hardened**：正确实现服务端权威席位控制、设备密钥持有证明、签名离线许可证和严格验签。
- **Vulnerable**：只在本地靶机中逐项引入有意缺陷，必须与 Hardened 版本配套回归测试。
- 每道题先提供无答案的学员说明；维护者解题笔记单独存放。
- 不连接第三方生产授权系统，不使用真实账号或生产密钥。
