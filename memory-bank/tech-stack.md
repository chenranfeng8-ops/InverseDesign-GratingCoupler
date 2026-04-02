# 技术栈建议（最简单但健壮）

## 1. 设计原则

- 先可用、后优化：优先打通“仿真-优化-绘图-GDS”全链路。
- 最小依赖：能用标准库就不用新库，避免复杂部署。
- 后端解耦：把 Tidy3D/Lumerical 差异封装在适配层，业务层不感知具体仿真器。
- 可复现优先：固定参数、固定随机种子、固定输出目录结构。

## 2. 推荐技术栈

## 2.1 语言与运行环境

- Python 3.11
- `uv` + `.venv`（依赖管理与隔离）
- Windows 本地环境（与 Lumerical 常见部署一致）

理由：
- 与现有项目一致（Python）
- 上手成本最低
- 对脚本化研发流程最友好

## 2.2 核心仿真与优化

- Lumerical FDTD Python API（主仿真后端）
- `numpy`（数组与数值计算）
- `scipy`（可选，用于优化器或数值梯度；若已有稳定方案可不启用）

理由：
- Lumerical 官方接口是目标能力本体
- `numpy` 是最稳妥基础依赖
- `scipy` 按需引入，避免过早复杂化

## 2.3 数据与配置

- `dataclasses`（标准库，参数结构化）
- `json` / `pathlib` / `logging`（标准库）
- `pydantic`（可选，仅当参数校验复杂时引入）

理由：
- 先用标准库可显著降低故障面
- 配置与日志结构化后，调试与复现更稳

## 2.4 可视化与输出

- `matplotlib`（结果绘图）
- `numpy.savez` + `json`（中间结果与元数据落盘）

理由：
- 与现有脚本一致，迁移成本最低
- 输出格式通用，便于后处理

## 2.5 GDS 导出

- 优先：Lumerical 原生导出能力（若可满足）
- 备选：`gdstk`（仅在原生能力不满足层映射/几何需求时启用）

理由：
- “原生优先”最简最稳
- `gdstk` 作为兜底，不提前增加复杂度

## 2.6 测试与质量保障

- `pytest`（单元 + 集成）
- `ruff`（lint）
- `black`（格式化）

理由：
- 轻量且成熟
- 足够支撑“每步可验证”的交付方式

## 3. 目录与模块最小建议

```text
project/
  prd.md
  tech-stack.md
  implementation-plan.md
  src/
    config/           # 参数与映射
    backend/          # Lumerical 适配层
    optimizer/        # 目标函数与优化流程
    postprocess/      # 绘图与导出
    pipeline/         # 端到端编排
  tests/
    unit/
    integration/
  artifacts/
    logs/
    figures/
    gds/
    runs/
```

## 4. 版本与依赖策略

- 采用锁定依赖版本（`uv.lock`）
- Lumerical 版本作为强约束写入 README 与运行日志
- 新增依赖必须说明：用途、替代方案、回滚方式

## 5. 最终建议（结论）

最简单但健壮的落地组合：
- 必选：`Python 3.11 + Lumerical API + numpy + matplotlib + pytest + ruff + black`
- 条件可选：`scipy`（优化策略需要时）、`gdstk`（GDS 原生导出不足时）、`pydantic`（参数复杂时）

该组合可以在最小复杂度下满足 PRD 的三大核心目标：
- 反向设计流程不变
- 结果绘制可复现
- GDS 可导出与可检查
