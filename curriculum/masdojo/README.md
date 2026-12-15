# MASDojo 上游课程｜章节目录

本课程收录 MASDojo 固定审查版本中的 **30 道 Android 安全训练任务**，按主题拆分为 11 章。每章保留任务编号、前置任务、难度、操作目标、提交内容和验收重点。

> **来源与边界：** 这是上游项目的中文学习讲义，不是 ArmorLab-X 自研靶机。上游仓库、许可证、题目行为和评分实现以固定提交为准。仅在本地自建或明确授权的实验设备、模拟器和服务端中操作。

- 上游仓库：[rayhanhanaputra/MASDojo](https://github.com/rayhanhanaputra/MASDojo)
- 固定审查提交：`8689d73caa34aba29f9cf3cfd938ac2075abfea7`
- 课程规模：11 章 / 30 题
- 建议顺序：按章节编号完成，并满足每题的前置条件。

| 章节 | 内容 | 题目编号 | 题数 |
|---|---|---:|---:|
| [第 01 章](modules/01-environment-and-apk.md) | 实验环境与 APK 初识 | 01–02 | 2 |
| [第 02 章](modules/02-static-analysis-and-strings.md) | 静态逆向、接口与字符串分析 | 03–05 | 3 |
| [第 03 章](modules/03-frida-runtime.md) | Frida 动态分析与运行时逻辑 | 06–07 | 2 |
| [第 04 章](modules/04-rasp-and-integrity.md) | RASP、设备环境与完整性检测 | 08–14 | 7 |
| [第 05 章](modules/05-local-storage-and-secrets.md) | 本地存储与敏感信息 | 15–17 | 3 |
| [第 06 章](modules/06-cryptography-and-key-recovery.md) | 密码学与密钥恢复 | 18–19 | 2 |
| [第 07 章](modules/07-android-components-and-permissions.md) | Android 组件、导出边界与权限 | 20–23 | 4 |
| [第 08 章](modules/08-network-and-certificate-validation.md) | 网络通信与证书校验 | 24–26 | 3 |
| [第 09 章](modules/09-backend-api-and-authentication.md) | 后端 API 与身份认证 | 27–28 | 2 |
| [第 10 章](modules/10-privacy-and-third-party-sdks.md) | 隐私与第三方 SDK 数据流 | 29 | 1 |
| [第 11 章](modules/11-integrated-challenge.md) | 全链路综合实战 | 30 | 1 |

## 每题统一学习流程

1. 阅读任务目标、难度、前置任务和提交要求。
2. 固定实验对象：记录 APK / 文件 SHA-256、版本、ABI、模拟器和工具版本。
3. 先做静态分析，再进行必要的动态观察。
4. 每次实验只验证一个假设，保留原始输入与输出。
5. 将结论标记为 `OBSERVED`（已观察）、`INFERRED`（推断）或 `UNKNOWN`（未知）。
6. 按题目要求提交脚本、日志、截图或结果文件。
7. 复位靶机并确认结果可重复。

## 重要说明

- 章节保留上游题目语义，不会把上游题目伪装成 ArmorLab-X 原创题。
- 章节讲义已整理，不代表所有任务均已在本仓库集成或通过本仓库 Runner 验收。
- 自研授权系统课程见 [LicenseLab 12 章课程](../licenselab/README.md)。
