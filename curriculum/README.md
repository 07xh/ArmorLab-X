# Curriculum

Challenge specifications will live here. Each challenge must include:

- objective and prerequisites;
- target artifact and SHA-256;
- allowed environment and reset procedure;
- learner-facing brief without solution spoilers;
- maintainer solution stored separately;
- deterministic grader and expected evidence;
- difficulty, estimated time, and learning outcomes.

## LicenseLab 专项课程

ArmorLab 自建授权系统课程与外部 MASDojo 任务分开维护，包含 12 个 Android / Windows / Server 授权分析等级。

- [LicenseLab 课程说明](licenselab/README.md)
- [机器可读任务定义](licenselab/levels.toml)

每题包含学习目标、前置关系、验收条件和证据要求；由 `scripts/check_curriculum.py` 检查编号唯一性、前置题目和依赖 DAG。
