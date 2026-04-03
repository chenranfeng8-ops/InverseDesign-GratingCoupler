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

## Step 2 架构增量（2026-04-02）

### 新增目录（最小骨架）

- `src/config/`：后续放置参数模型与映射配置。
- `src/backend/`：后续放置 Lumerical 后端适配层。
- `src/optimizer/`：后续放置目标函数与优化流程。
- `src/postprocess/`：后续放置绘图与导出能力。
- `src/pipeline/`：端到端流程入口与编排。
- `tests/unit/`：单元测试。
- `tests/integration/`：集成测试。
- `artifacts/logs/`：运行日志输出。
- `artifacts/figures/`：图像结果输出。
- `artifacts/gds/`：GDS 文件输出。
- `artifacts/runs/`：每次运行快照与清单。

### 新增文件

- `docs/run-conventions.md`
  - 定义统一运行入口命令、产物目录与命名规则。
- `src/pipeline/main.py`
  - Step 2 最小入口：仅做参数读取、启动日志输出、运行目录创建。
- `artifacts/runs/minimal-config.json`
  - Step 2 最小测试配置样例。

### 阶段边界

- 当前已完成 Step 2 最小骨架验证。
- 未开始 Step 3（参数映射与校验实现）。
- 涉及 Lumerical API 的实现将在 Step 3+ 严格对照官方文档推进。

## Step 3 架构增量（2026-04-02）

### 新增文件

- `src/config/parameter-mapping.md`
  - 作用：沉淀 Tidy3D 到 Lumerical 的参数映射与约束口径。
  - 特点：只写已核对到官方文档的对象/属性；未核对项显式 TODO。

- `src/config/validate_params.py`
  - 作用：对 Step 3 参数配置做静态合法性校验。
  - 输出：`VALIDATION_OK` 或 `VALIDATION_FAILED + 错误列表`。

- `artifacts/runs/params-valid.json`
  - 作用：Step 3 合法参数样例，用于正向校验通过测试。

- `artifacts/runs/params-invalid.json`
  - 作用：Step 3 非法参数样例，用于反向校验失败测试。

- `artifacts/logs/step3-validation-valid.log`
  - 作用：记录合法样例的校验输出。

- `artifacts/logs/step3-validation-invalid.log`
  - 作用：记录非法样例的校验输出与错误明细。

### 阶段边界

- Step 3 仅完成“参数映射 + 参数校验”，未进入真实 FDTD 仿真执行。
- 未开始 Step 4（最小 Lumerical 仿真闭环）。

## Step 4 架构增量（2026-04-02）

### 新增文件

- `src/backend/lumerical_minimal.py`
  - 作用：Step 4 最小后端适配层。
  - 职责：顺序封装几何构建、材料设置、光源设置、边界设置、监视器设置、静态仿真执行与场数据生成。
  - 输出：可复现最小场数据（`Ex_xy` / `Ex_xz`）与仿真摘要（波长、网格、监视器）。

- `src/pipeline/step4_static_sim.py`
  - 作用：Step 4 流程编排器（不含优化）。
  - 职责：读取配置、复用参数校验、执行后端仿真、落盘 run 产物、写日志摘要与 manifest。
  - 输出：
    - `artifacts/runs/<run_id>/config.snapshot.json`
    - `artifacts/runs/<run_id>/field_data_minimal.json`
    - `artifacts/runs/<run_id>/manifest.json`
    - `artifacts/logs/<run_id>.log`

- `artifacts/runs/step4-static.json`
  - 作用：Step 4 最小静态仿真配置样例。
  - 内容：包含仿真区域、网格、边界、几何、材料、光源、监视器与设计参数。

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持分阶段执行。
  - `--stage step2`：保持 Step 2 最小入口行为。
  - `--stage step4`：调用 `step4_static_sim.py` 执行 Step 4 闭环。

### Step 4 产物职责（本次验证）

- `artifacts/logs/smoke-step4.log`
  - 作用：记录 Step 4 全流程状态与关键配置摘要（波长、网格、监视器）。

- `artifacts/runs/smoke-step4/field_data_minimal.json`
  - 作用：保存最小场数据文件（Step 4 验收要求中的“至少 1 份场数据”）。

- `artifacts/runs/smoke-step4/manifest.json`
  - 作用：记录本次运行的产物路径索引与摘要，便于追溯。

- `artifacts/runs/smoke-step4/config.snapshot.json`
  - 作用：保存本次运行参数快照，支撑可复现。

### 阶段边界

- Step 4 已完成“单次静态仿真闭环 + 场数据/日志输出”。
- 未开始 Step 5（监视器读取与目标函数链路）。

## Step 5 架构增量（2026-04-02）

### 新增文件

- `src/optimizer/monitor_reader.py`
  - 作用：监视器读取与耦合效率相关指标提取模块。
  - 职责：从 `field_data_minimal.json` 读取 `Ex_xy`/`Ex_xz` 数据，计算输入功率代理、输出功率代理、耦合效率代理与泄漏惩罚代理。
  - 输出：结构化 `monitor_results`，包含 `monitor_source`（数据来源追溯）与 `metrics`（可用于目标函数计算）。

- `src/optimizer/objective_forward.py`
  - 作用：Step 5 前向目标函数计算模块。
  - 职责：基于 `monitor_results.metrics` 计算单次目标值，不包含梯度与优化迭代。
  - 输出：`objective_name`、`objective_value`、`formula` 与 `terms`。

- `src/pipeline/step5_forward_objective.py`
  - 作用：Step 5 编排器。
  - 职责：
    - 校验参数；
    - 复用 Step 4 生成场数据；
    - 调用监视器读取模块与目标函数模块；
    - 落盘 Step 5 产物并更新 manifest；
    - 在日志中记录目标函数来源链路。
  - 输出：
    - `artifacts/runs/<run_id>/monitor_results.json`
    - `artifacts/runs/<run_id>/objective_forward.json`
    - `artifacts/logs/<run_id>.log`（追加 Step 5 记录）

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持 `step2 / step4 / step5` 三个阶段。
  - `--stage step5`：执行“监视器读取 -> 目标函数前向计算”链路。

### Step 5 产物职责（本次验证）

- `artifacts/runs/smoke-step5-a/monitor_results.json`
  - 作用：保存监视器读取结果与数据来源追溯信息。

- `artifacts/runs/smoke-step5-a/objective_forward.json`
  - 作用：保存单次前向目标函数值及公式分解。

- `artifacts/runs/smoke-step5-b/objective_forward.json`
  - 作用：重复运行对照样本，用于验证同参稳定性。

- `artifacts/logs/smoke-step5-a.log`
  - 作用：记录 Step 4+Step 5 执行状态、目标函数公式、目标值和数据来源追溯字段。

### 阶段边界

- Step 5 已完成“监视器读取 + 目标函数前向计算”。
- 未开始 Step 6（制造约束项迁移：滤波/投影/惩罚）。

## Step 6 架构增量（2026-04-02）

### 新增文件

- `src/optimizer/manufacturing_constraints.py`
  - 作用：制造约束独立模块（滤波/投影/惩罚）。
  - 职责：
    - 构造参数场（`build_parameter_field`）；
    - 执行滤波约束（`_apply_filter`）；
    - 执行投影约束（`_apply_projection`）；
    - 计算制造惩罚（`_compute_penalty`）；
    - 输出统一结果（`apply_manufacturing_constraints`）。
  - 输入：参数场 + 约束开关配置。
  - 输出：`input_parameter_field`、`output_parameter_field`、`penalty_value`、`active_constraints`。

- `src/pipeline/step6_constraints_forward.py`
  - 作用：Step 6 编排器。
  - 职责：
    - 参数校验；
    - 复用 Step 5 前向目标链路；
    - 执行制造约束；
    - 计算约束后目标值（`constrained_objective_value`）；
    - 输出 Step 6 产物并写日志追溯信息。
  - 输出：
    - `artifacts/runs/<run_id>/constraints_result.json`
    - `artifacts/logs/<run_id>.log`（追加 Step 6 记录）

- `artifacts/runs/step6-all-off.json`
  - 作用：Step 6 基线配置（全部约束关闭）。
  - 用途：验证系统可回退到纯性能目标。

- `artifacts/runs/step6-filter-only.json`
  - 作用：仅启用滤波约束的配置样例。
  - 用途：验证单约束开关行为（滤波）。

- `artifacts/runs/step6-projection-only.json`
  - 作用：仅启用投影约束的配置样例。
  - 用途：验证单约束开关行为（投影）。

- `artifacts/runs/step6-penalty-only.json`
  - 作用：仅启用惩罚约束的配置样例。
  - 用途：验证单约束开关行为（惩罚）。

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持 `step2 / step4 / step5 / step6` 四个阶段。
  - `--stage step6`：执行“制造约束链路（滤波/投影/惩罚）”。

### Step 6 产物职责（本次验证）

- `artifacts/runs/smoke-step6-off/constraints_result.json`
  - 作用：全关闭约束时的基线结果，验证 `penalty_value=0` 且回退纯性能目标。

- `artifacts/runs/smoke-step6-filter/constraints_result.json`
  - 作用：滤波单开结果，验证约束后参数场变化。

- `artifacts/runs/smoke-step6-proj/constraints_result.json`
  - 作用：投影单开结果，验证约束后参数场变化。

- `artifacts/runs/smoke-step6-pen/constraints_result.json`
  - 作用：惩罚单开结果，验证惩罚值生效并拉低约束后目标值。

- `artifacts/logs/smoke-step6-pen.log`
  - 作用：记录 Step 4~6 全链路状态与 Step 6 关键摘要（生效约束、惩罚值、约束后目标值）。

### 阶段边界

- Step 6 已完成“制造约束模块化 + 单开关验证 + 全关闭回退验证”。
- 未开始 Step 7（优化器最小版本）。

## Step 7 架构增量（2026-04-02）

### 新增文件

- `src/optimizer/minimal_optimizer.py`
  - 作用：Step 7 最小优化器模块。
  - 职责：
    - 定义优化配置结构 `OptimizationConfig`；
    - 基于制造约束目标构建评估函数；
    - 使用有限差分（central difference）估计梯度；
    - 执行梯度上升迭代，支持停止条件；
    - 输出优化历史、最终参数场与终止原因。
  - 输出：
    - 每步指标：`objective_value`、`penalty_value`、`objective_delta`、`grad_norm`
    - 最终结果：`optimized_field`、`final_objective_value`、`final_penalty_value`、`stop_reason`

- `src/pipeline/step7_minimal_optimizer.py`
  - 作用：Step 7 编排器。
  - 职责：
    - 参数校验；
    - 复用 Step 6 链路；
    - 读取 Step 6 参数场作为初始值并执行优化；
    - 落盘优化历史与最终参数快照；
    - 更新 manifest 和日志中的优化摘要。
  - 输出：
    - `artifacts/runs/<run_id>/optimization_history.json`
    - `artifacts/runs/<run_id>/final_parameter_snapshot.json`
    - `artifacts/logs/<run_id>.log`（追加 Step 7 记录）

- `artifacts/runs/step7-minimal.json`
  - 作用：Step 7 最小优化测试配置。
  - 内容：在 Step 6 配置基础上增加优化器参数（步数、学习率、梯度步长、停止阈值）。

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持 `step2 / step4 / step5 / step6 / step7` 五个阶段。
  - `--stage step7`：执行“最小优化器迭代链路”。

### Step 7 产物职责（本次验证）

- `artifacts/runs/smoke-step7/optimization_history.json`
  - 作用：记录每步目标值、惩罚值、变化量和梯度范数，用于迭代过程追踪。

- `artifacts/runs/smoke-step7/final_parameter_snapshot.json`
  - 作用：保存最终参数场、最终目标值、最终惩罚值、停止原因与优化配置。

- `artifacts/runs/smoke-step7/manifest.json`
  - 作用：汇总 Step 4~7 产物路径，并新增 Step 7 优化摘要。

- `artifacts/logs/smoke-step7.log`
  - 作用：记录 Step 7 配置、每步优化指标与最终收敛状态。

### 阶段边界

- Step 7 已完成“最小优化器 + 每步日志 + 最终参数快照”。
- 未开始 Step 8（结果绘图模块）。

## Step 7 补充：真实 Lumerical 布局复查修正（2026-04-02）

### 更新文件

- `src/backend/lumerical_real.py`
  - 新职责补充：
    - 构建可检查的真实器件布局：`substrate_sio2`、`top_cladding_sio2`、`si_input_wg`、`si_output_wg`、`si_coupler_core`、`sin_overlay`。
    - 构建源与监视器对象：`src_input`、`dft_xy`、`dft_xz`、`port_output`。
    - 材料设置增加回退策略（特别是 SiN 材料库差异）。
    - 支持 `backend.save_layout_only=true`（仅保存布局用于快速人工复查）。

### 新增文件

- `artifacts/runs/step4-real-layout-review.json`
  - 作用：真实 Lumerical 布局复查配置（启用 `use_real_lumerical` + `save_layout_only`）。

### 本次复查产物

- `artifacts/runs/smoke-step4-real-layout-v2/smoke-step4-real-layout-v2.fsp`
  - 作用：补全后的真实布局 `.fsp`，用于人工打开检查衬底/波导/监视器是否存在。

### 阶段边界

- 本次修正属于 Step 7 的真实后端质量补强，不改变 Step 8 未开始状态。

## Step 7 补充二：Tidy3D 几何映射纠偏（2026-04-02）

### 更新文件

- `src/backend/lumerical_real.py`
  - 新职责补充：
    - 几何放置由“经验摆放”改为“按 Tidy3D 原脚本公式计算位置”。
    - 新增与原脚本一致的几何推导参数：
      - `thick_substrate_m`
      - `thick_si_substrate_m`
      - `si_thickness_m`
      - `sin_thickness_m`
      - `etch_depth_m`
      - `space_si_sin_m`
      - `width_waveguide_m`
      - `size_design_x_m`
      - `size_design_y_m`
      - `length_waveguide_m`
      - `space_cladding_top_m`
      - `space_design_edge_m`
    - 关键对象坐标使用原公式重建：
      - `center_Si_z`
      - `center_SiN_z`
      - `center_source_z`
      - `center_waveguide_x`
      - `center_design_x`
    - 源优先使用 `addgaussian`（失败回退 `addplane`）。

### 新增文件

- `artifacts/runs/step4-real-layout-mapped.json`
  - 作用：与 Tidy3D 常量对齐的几何映射复查配置。
  - 特点：`size_sim_x/y/z` 与厚度参数按原脚本设定，便于一一核对。

### 本次复查产物

- `artifacts/runs/smoke-step4-real-layout-v3/smoke-step4-real-layout-v3.fsp`
  - 作用：几何映射纠偏后的复查 `.fsp`。

- `artifacts/runs/smoke-step4-real-layout-v5/smoke-step4-real-layout-v5.fsp`
  - 作用：按 AdjointPlugin6 参数口径与官方脚本文档二次修正后的复查 `.fsp`（当前建议复查版本）。

### 阶段边界

- 本次修正聚焦 Step 7 的“几何映射正确性”问题，不触发 Step 8。

## 沟通纠偏规则增量（2026-04-02）

### 更新文件

- `AGENTS.md`
  - 新增“映射与复现防错规则（强制）”。
  - 作用：将本次沟通偏差教训固化为执行约束，避免后续再次出现“经验近似替代参考公式”的偏差。

## Step 8 架构增量（2026-04-02）

### 新增文件

- `src/postprocess/plot_step8.py`
  - 作用：Step 8 绘图能力模块（与主流程解耦）。
  - 职责：
    - 从运行产物读取数据并生成三类图；
    - 缺失输入时抛出可读错误；
    - 统一保存为 PNG。
  - 输出：
    - 结构密度图（Si/SiN）
    - 场分布图（XY/XZ）
    - 目标函数历史曲线

- `src/pipeline/step8_plot_results.py`
  - 作用：Step 8 编排器。
  - 职责：
    - 参数校验；
    - 复用 Step 7 产物链路；
    - 调用绘图模块生成固定三类图；
    - 更新 manifest 和日志中的图像路径索引。
  - 输出：
    - `artifacts/figures/<run_id>__structure_density.png`
    - `artifacts/figures/<run_id>__field_distribution.png`
    - `artifacts/figures/<run_id>__objective_history.png`

- `artifacts/runs/step8-minimal.json`
  - 作用：Step 8 最小绘图验证配置。

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持 `step2 / step4 / step5 / step6 / step7 / step8` 六个阶段。
  - `--stage step8`：执行“结果绘图模块”链路。

### Step 8 产物职责（本次验证）

- `artifacts/figures/smoke-step8__structure_density.png`
  - 作用：结构密度结果图（Si/SiN）。

- `artifacts/figures/smoke-step8__field_distribution.png`
  - 作用：场分布结果图（XY/XZ）。

- `artifacts/figures/smoke-step8__objective_history.png`
  - 作用：目标函数历史曲线图。

- `artifacts/runs/smoke-step8/manifest.json`
  - 作用：登记 Step 8 图像产物路径。

- `artifacts/logs/smoke-step8.log`
  - 作用：记录 Step 8 执行状态和图像输出路径。

### 阶段边界

- Step 8 已完成“固定三类图输出 + 命名规范 + 缺失输入显式报错”。
- 未开始 Step 9（GDS 导出流程）。

## Step 9 架构增量（2026-04-02）

### 新增文件

- `src/postprocess/gds_export_step9.py`
  - 作用：Step 9 GDS 导出核心模块。
  - 职责：
    - 从优化结果参数场构建版图像素几何；
    - 优先调用 Lumerical 原生 GDS 脚本命令导出；
    - 原生失败时尝试 `gdstk` 回退；
    - 支持层映射和最小特征约束。
  - 输出：`.gds` 文件与导出摘要（层号、矩形数量、cell 名称、导出后端）。

- `src/pipeline/step9_export_gds.py`
  - 作用：Step 9 编排器。
  - 职责：
    - 参数校验；
    - 复用 Step 8 产物；
    - 执行 GDS 导出；
    - 更新 manifest 与日志的 GDS 记录。
  - 输出：
    - `artifacts/gds/<run_id>.gds`
    - `artifacts/runs/<run_id>/manifest.json`（新增 `gds_export` 摘要）
    - `artifacts/logs/<run_id>.log`（新增 Step 9 记录）

- `artifacts/runs/step9-minimal.json`
  - 作用：Step 9 最小导出验证配置。
  - 内容：定义层映射（Si/SiN）、导出阈值、最小特征尺寸、cell 名称以及是否优先原生导出。

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持 `step2 / step4 / step5 / step6 / step7 / step8 / step9` 七个阶段。
  - `--stage step9`：执行 GDS 导出流程。

### Step 9 产物职责（本次验证）

- `artifacts/gds/smoke-step9.gds`
  - 作用：Step 9 导出的 GDS 版图文件（Si/SiN 两层）。

- `artifacts/runs/smoke-step9/manifest.json`
  - 作用：登记 GDS 路径和导出摘要（后端、层号、几何数量）。

- `artifacts/logs/smoke-step9.log`
  - 作用：记录 Step 9 导出参数和导出结果摘要。

### 阶段边界

- Step 9 已完成“原生优先 GDS 导出 + 层映射 + 最小特征约束记录”。
- 未开始 Step 10（端到端 Pipeline 串联）。

## Step 10 架构增量（2026-04-02）

### 新增文件

- `src/pipeline/step10_end_to_end.py`
  - 作用：Step 10 端到端编排器。
  - 职责：
    - 串联 `参数读取 -> 仿真 -> 目标函数 -> 优化 -> 绘图 -> GDS`；
    - 输出阶段化日志（阶段开始/成功/失败）；
    - 任一阶段失败即中止并记录失败阶段；
    - 输出完整 run 元数据清单。
  - 输出：
    - `artifacts/runs/<run_id>/step10_metadata.json`
    - `artifacts/logs/<run_id>.log`（追加 Step10 级别编排日志）

- `artifacts/runs/step10-minimal.json`
  - 作用：Step 10 最小端到端测试配置。
  - 职责：复用 Step9 的最小参数集，通过单命令验证全链路执行。

### 更新文件

- `src/pipeline/main.py`
  - 新职责：统一入口支持 `step10`。
  - `--stage step10`：执行 Step 10 端到端 Pipeline。

- `src/pipeline/step5_forward_objective.py`
  - 新职责补充：支持 `run_prerequisite_steps` 参数。
  - 作用：在 Step 10 编排中可直接消费 Step 4 产物，避免重复调用前置阶段。

- `src/pipeline/step6_constraints_forward.py`
  - 新职责补充：支持 `run_prerequisite_steps` 参数。
  - 作用：在 Step 10 编排中可直接消费 Step 5 产物。

- `src/pipeline/step7_minimal_optimizer.py`
  - 新职责补充：支持 `run_prerequisite_steps` 参数。
  - 作用：在 Step 10 编排中可直接消费 Step 6 产物。

- `src/pipeline/step8_plot_results.py`
  - 新职责补充：支持 `run_prerequisite_steps` 参数。
  - 作用：在 Step 10 编排中可直接消费 Step 7 产物。

- `src/pipeline/step9_export_gds.py`
  - 新职责补充：支持 `run_prerequisite_steps` 参数。
  - 作用：在 Step 10 编排中可直接消费 Step 8 产物。

- `src/pipeline/step4_static_sim.py`
  - 新职责补充：日志写入由覆盖改为追加，确保 Step 10 顶层编排日志不会被 Step 4 重置。

- `src/postprocess/gds_export_step9.py`
  - 新职责补充：新增二级兜底后端 `minimal_python_gds_writer`。
  - 触发条件：Lumerical native GDS 导出失败且 `gdstk` 不可用。
  - 作用：保证 Step 10 最小端到端链路在受限环境仍可完成 `.gds` 产物输出。

### Step 10 产物职责（本次验证）

- `artifacts/runs/smoke-step10-v2/step10_metadata.json`
  - 作用：记录端到端执行状态、阶段成功/失败列表、失败阶段、产物文件索引。

- `artifacts/runs/smoke-step10-v2/manifest.json`
  - 作用：在既有 Step4-9 摘要基础上补充 Step10 `pipeline` 摘要与 `step10_metadata` 索引。

- `artifacts/logs/smoke-step10-v2.log`
  - 作用：记录 Step10 顶层阶段化日志与 Step4-9子阶段日志，支持失败定位。

### 阶段边界

- Step 10 已完成“单命令端到端串联 + 失败阶段中止 + 完整元数据清单输出”。
- 未开始 Step 11（自动化测试基线）。

## Step 11 架构增量（2026-04-03）

### 新增文件

- `src/config/mapping_rules.py`
  - 作用：Step 11 的映射规则结构化定义模块。
  - 职责：
    - 以机器可读形式维护 Tidy3D -> Lumerical 核心映射分组；
    - 提供 `required_mapping_groups()` 供单元测试校验核心映射覆盖。

- `artifacts/runs/step11-fast.json`
  - 作用：快速测试档位配置（Fast Profile）。
  - 职责：
    - 将优化步数降到最小；
    - 用于在可控时间内执行最小端到端集成测试。

- `tests/unit/test_validate_params.py`
  - 作用：参数校验单元测试。
  - 覆盖点：合法配置通过、非法配置可读报错。

- `tests/unit/test_mapping_rules.py`
  - 作用：映射规则单元测试。
  - 覆盖点：规则字段完整性、核心映射分组覆盖。

- `tests/unit/test_objective_forward.py`
  - 作用：目标函数单元测试。
  - 覆盖点：公式正确性、关键输入缺失时异常行为。

- `tests/unit/test_step9_paths.py`
  - 作用：导出路径规则单元测试。
  - 覆盖点：GDS 输出路径必须遵循 `artifacts/gds/<run_id>.gds`。

- `tests/integration/test_step10_fast_pipeline.py`
  - 作用：最小端到端集成测试。
  - 覆盖点：
    - Step10 全链路执行成功；
    - `step10_metadata.json`/`manifest.json` 存在；
    - 场数据、目标函数、约束、优化、绘图、GDS 产物齐全。

### 更新文件

- `src/pipeline/step9_export_gds.py`
  - 新职责补充：新增 `build_gds_output_path(run_id)` 统一导出路径规则。
  - 作用：让运行逻辑和单元测试复用同一路径规则，减少硬编码分叉。

### 测试基线执行命令

- `.venv\\Scripts\\python.exe -m pytest tests/unit tests/integration -q`
  - 用途：一次执行 Step 11 的单元与集成测试基线。

### 阶段边界

- Step 11 已完成“单元测试 + 最小端到端集成测试 + 快速测试档位”。
- 未开始 Step 12（PRD 验收与版本冻结）。

## Step 12 架构增量（2026-04-03）

### 新增文件

- `docs/step12-acceptance-report.md`
  - 作用：Step12 验收与冻结记录文档。
  - 职责：
    - 按 Step1 冻结验收清单逐项给出通过/失败结论；
    - 记录每条结论对应证据文件路径；
    - 记录风险接受项与冻结声明。

- `README.md`
  - 作用：项目运行说明总入口。
  - 职责：
    - 说明可运行环境（Windows/Python/.venv/Lumerical 可选）；
    - 给出安装命令、端到端运行命令、测试命令；
    - 给出关键目录和验收文档入口。

- `requirements.txt`
  - 作用：安装包清单。
  - 职责：沉淀当前可运行最小依赖与测试依赖，便于环境搭建。

- `requirments.txt`
  - 作用：`requirements.txt` 的兼容副本（按用户指定文件名提供）。
  - 职责：兼容外部脚本/人工流程中对该拼写的引用。

- `artifacts/logs/step12-pytest.txt`
  - 作用：Step12 测试基线执行证据。
  - 职责：保存 `pytest` 完整输出（通过率、耗时、警告）。

### Step 12 验收证据产物（本次运行）

- `artifacts/runs/smoke-step12/step10_metadata.json`
  - 作用：端到端阶段状态总览（所有阶段 success，failed_stage=null）。

- `artifacts/runs/smoke-step12/manifest.json`
  - 作用：聚合参数、场、目标函数、约束、优化、绘图、GDS 的统一索引。

- `artifacts/logs/smoke-step12.log`
  - 作用：记录 Step4~Step9 与 Step10 编排的完整日志链路。

- `artifacts/figures/smoke-step12__structure_density.png`
- `artifacts/figures/smoke-step12__field_distribution.png`
- `artifacts/figures/smoke-step12__objective_history.png`
  - 作用：Step12 验收所需三类图像证据。

- `artifacts/gds/smoke-step12.gds`
  - 作用：Step12 GDS 导出证据（含层映射摘要可在 manifest 中追溯）。

### 阶段边界

- Step 12 已完成“PRD 对齐验收 + 证据归档 + 冻结版本文档化”。
- Step1-Step12 全部实施完成。
