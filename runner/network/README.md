# Network Runner adapter

**状态：** 本地 CLI 骨架已实现；当前没有任何网络靶场达到 verified，因此 Runner 会拒绝启动所有候选目标。

## 当前实现

- 从 labs/catalog.toml 读取唯一靶场清单。
- 只接受清单中的 lab_id，不接受任意 Compose 文件路径、Docker 参数或 shell 命令。
- 只有 status=verified、上游 ref 固定、镜像 sha256 digest 固定且 Compose 安全检查通过的目标才允许执行生命周期操作。
- 支持 list、doctor、preflight、start、status、stop、reset。
- start 和 reset 必须显式传入 --confirm。
- 支持 --dry-run；dry-run 不会启动或停止容器。
- 不在 Web 服务或 AI Mentor 中挂载 Docker Socket。

## 环境要求

- Windows 10/11。
- Docker Desktop，使用 WSL2 后端。
- Python 3.11 或更新版本。

## 命令

在仓库根目录运行：

- python runner/network/labctl.py list
- python runner/network/labctl.py doctor
- python runner/network/labctl.py preflight juice-shop
- python runner/network/labctl.py --dry-run start juice-shop
- python runner/network/labctl.py start juice-shop --confirm
- python runner/network/labctl.py status juice-shop
- python runner/network/labctl.py stop juice-shop
- python runner/network/labctl.py reset juice-shop --confirm

当前 preflight 对 Juice Shop 返回 BLOCKED 是预期行为：镜像 digest 未固定，catalog 状态仍是 candidate，不能启动。

## 第一批目标

OWASP Juice Shop v20.5.0 的本地 Compose 配置已暂存，具备以下静态约束：

- 仅发布 127.0.0.1:3000。
- 只加入 internal Docker bridge。
- 使用上游非 root 用户 65532。
- 删除全部 Linux capabilities。
- 启用 no-new-privileges。
- 设置 CPU、内存和 PID 限制。
- 不挂载 Docker Socket、宿主机目录或设备。

这只是配置审查结果，不等于镜像 digest 已固定或 Windows 主机运行已成功。

## 验收门槛

1. 记录上游 tag 对应 commit 和许可证。
2. 获取并固定 OCI 镜像 sha256 digest，Compose image 必须使用该 digest。
3. CI 验证 Compose 配置和隔离规则。
4. 在用户 Windows + Docker Desktop 环境完成启动、健康检查、浏览器访问、停止和 reset。
5. 验证 reset 只影响本实验专属容器、网络和卷。
6. 保存镜像 digest、端口映射、容器状态和运行日志后，才把 catalog 状态提升为 verified。

## 安全边界

- 不允许目标端口绑定到 0.0.0.0 或宿主机 LAN 地址。
- 不允许 host network、privileged、Docker Socket、host device 或不必要的宿主机目录挂载。
- 默认禁止漏洞目标访问公网。
- AI Mentor 只能解释用户提供的输出和证据，不获得任意 shell、Docker API 或自动攻击执行权限。
