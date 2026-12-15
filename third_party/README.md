# 第三方项目与依赖

本目录用于登记经审查后采用的上游项目、固定版本、许可证、来源和校验信息。当前不直接复制任何上游源码。

## 引入规则

1. 记录项目名称、官方仓库地址和固定 commit / release。
2. 核实许可证及其对修改、分发和商业使用的限制。
3. 记录源码或制品 SHA-256，确保下载结果可复现。
4. 检查构建脚本、依赖来源、网络访问和运行权限。
5. 通过安全审查后，才允许以 submodule、下载脚本或明确许可的方式引入。

## 当前参考项目

- [MASDojo](https://github.com/rayhanhanaputra/MASDojo)：Android 训练平台候选。
- [OWASP MAS Crackmes](https://github.com/OWASP/mas-crackmes)：Android 逆向练习目标，保留 LGPL-3.0 边界。
- [N4TIVE](https://github.com/0xCD4/N4TIVE)：Native 练习参考，遵守 CC BY-NC 4.0。
- [My-Simple-Crackme](https://github.com/hovewoof/My-Simple-Crackme)：Windows Native 练习参考，采用前需核验许可证和构建。

详细审查结果见 [上游项目审查记录](../docs/audits/MASDOJO-2026-12-15.md) 与 [架构文档](../docs/ARCHITECTURE.md)。
