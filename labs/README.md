# ArmorLab-X Lab Catalog

本目录维护可复现靶场的机器可读清单。课程章节与运行靶标分离：课程描述学习目标，catalog 描述运行时、上游来源、版本固定状态和隔离要求。

## 状态含义

- candidate：候选项目，尚未通过完整审查；Runner 必须拒绝启动。
- audited：已完成源码、许可证、镜像、端口、网络和重置审查；仍未完成运行验收。
- verified：固定版本可重复部署，健康检查、隔离检查、停止和重置测试全部通过。
- reference-only：仅用于架构或课程参考，不由 Runner 启动。
- deferred：因资源、维护或技术条件暂缓。

## 固定版本规则

任何可启动靶标都必须填写不可变的上游 commit/tag 与容器镜像 digest。catalog 中出现 UNPINNED、pending 或 candidate 的项目不得被 Runner 启动。不得以 latest 作为复现基线。

## 运行安全

- 宿主机端口默认绑定 127.0.0.1。
- 内部目标使用独立 Docker 网络。
- 不将 Docker Socket 传入目标或攻击机容器。
- 不默认开放目标容器公网出站。
- reset 必须限制在单个 lab_id 的专用资源内。

当前条目见 catalog.toml。当前所有候选均未通过 ArmorLab-X 的实际运行验收。
