# Android 实验 Runner

**状态：规划中，尚未实现自动化 Runner。**

## 计划职责

- 检查 ADB、模拟器和测试设备连接状态。
- 安装、启动和复位本地实验 APK。
- 执行章节定义的测试步骤。
- 采集 Logcat、Frida 输出和实验代理记录。
- 按章节验收条件整理证据，并保留样本 SHA-256、设备信息和工具版本。

## 设计约束

- Runner 只操作自建或明确授权的靶机。
- 不读取或转发浏览器凭据、第三方生产账号或真实许可证。
- 采集脚本应可重复运行，原始证据不得被总结文本覆盖。
- 在真实模拟器验收前，本目录只作为设计说明。

## 关联资料

- [MASDojo 课程目录](../../curriculum/masdojo/README.md)
- [LicenseLab 课程目录](../../curriculum/licenselab/README.md)
