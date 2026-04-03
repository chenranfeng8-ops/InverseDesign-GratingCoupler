# 运行入口与产物命名约定（Step 2）

## 1. 统一运行入口约定

- 主入口命令（约定）：
  - `python -m src.pipeline.main --config artifacts/runs/minimal-config.json --run-id smoke-step2`
- 入口职责（约定）：
  - 校验参数文件路径
  - 打印启动日志（`startup_success`）
  - 打印参数读取日志（`params_loaded`）
  - 创建本次运行目录

> 说明：本阶段仅建立骨架与约定，不进入 Lumerical 仿真实现。

## 2. 产物目录约定

- 日志：`artifacts/logs/`
- 图像：`artifacts/figures/`
- GDS：`artifacts/gds/`
- 运行快照：`artifacts/runs/`

## 3. 命名规则约定

- `run_id` 格式：`<purpose>-<yyyymmdd>-<hhmmss>` 或显式传入固定 ID
- 日志文件：`artifacts/logs/<run_id>.log`
- 参数快照：`artifacts/runs/<run_id>/config.snapshot.json`
- 结果索引：`artifacts/runs/<run_id>/manifest.json`
- 图像文件：`artifacts/figures/<run_id>__<plot_name>.png`
- GDS 文件：`artifacts/gds/<run_id>.gds`

## 4. 最小测试约定（当前阶段）

- 仅验证入口、参数读取、目录创建与日志输出。
- 不执行真实 Lumerical API 调用。

## 5. 与 Lumerical 文档一致性约束

- 自 Step 3 起涉及 Lumerical API 的字段命名、对象创建、参数单位，必须逐项对照官方文档。
- 未在官方文档确认的接口行为，不允许进入实现。
