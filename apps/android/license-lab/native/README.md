# Android Native / JNI 模块预留区

**状态：接口预留，尚未加入 CMake 工程或 Native 二进制。**

Kotlin 侧预留入口：

- 包名：**com.armorlab.licenselab.nativebridge**
- 类：**NativeBridge**
- 动态库名：**armorlab_native**
- 当前探测接口：**isAvailable**
- 当前 JNI 方法声明：**nativeBuildInfo()**

## 后续实施范围

1. 增加 CMake / NDK 工程，使用 C++17。
2. 先构建不接触授权密钥的只读 Native Probe。
3. 为 Android Emulator 构建 x86_64，为实体 ARM64 设备构建 arm64-v8a。
4. 增加 JNI 注册与参数映射测试，保存 ELF、符号表和调用链证据。
5. 再逐步加入 Hardened / Vulnerable 授权校验样本，保持两套构建仅连接本地 LicenseLab。

## 安全与实现边界

- v0.1 的 Ed25519 设备私钥仍由 Kotlin 侧设备身份存储负责；Native Probe 不读取私钥。
- 未打包 libarmorlab_native.so 时，NativeBridge.isAvailable 返回 false。
- 不允许把第三方生产授权程序或生产密钥作为 Native 实验输入。
- 当前 Debug APK 不包含 Native 库；不能将 JNI / ARM64 章节描述为已完成。
