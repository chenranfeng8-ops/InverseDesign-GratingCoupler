# 架构说明

## 项目当前文件职责

### 根目录

- `Autograd16BilayerCoupler_code_only.py`
  - 原始 Tidy3D 版本参考实现（当前迁移基线）。
- `AGENTS.md`
  - 项目级强约束规则（Always）：
    - 开发前必须阅读 `memory-bank/`
    - 每步更新 `progress.md`
    - 里程碑更新 `architecture.md`
    - 严格模块化
- `pyproject.toml`
  - Python 项目元信息与依赖入口（当前最小配置）。
- `uv.lock`
  - 依赖锁文件，保障环境复现。

### memory-bank/

- `memory-bank/prd.md`
  - 产品需求基线，定义目标、范围、验收方向。
- `memory-bank/tech-stack.md`
  - 最简且健壮的技术栈决策文档。
- `memory-bank/implementation-plan.md`
  - 分步实施计划（每步含验证方式）。
- `memory-bank/progress.md`
  - 执行进度与验证记录（按步骤持续更新）。
- `memory-bank/architecture.md`
  - 当前文件（架构与文件职责说明，里程碑后更新）。

### docs/

- `docs/acceptance-checklist.md`
  - Step 1 新增：冻结后的验收清单。
  - 用途：定义“功能不变”验收口径、通过/失败标准、最小测试范围。

## 当前阶段边界

- 当前仅完成实施计划 Step 1。
- 未进入 Step 2（最小工程骨架）。
- 后续实现必须严格参照 Lumerical 官方文档。
