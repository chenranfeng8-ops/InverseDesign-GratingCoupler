# Tidy3D -> Lumerical 参数映射（Step 3）

## 目的

- 将 `Autograd16BilayerCoupler_code_only.py` 中关键参数映射到 Lumerical FDTD 可配置项。
- 本映射只列出已核对到官方文档的对象/属性；未核对项标记为 `TODO`。

## 映射表

| 参数组 | Tidy3D 参数/含义 | Lumerical 对象/属性（建议） | 校验规则 | 文档依据 |
|:--|:--|:--|:--|:--|
| 仿真区域 | `size_sim_x/y/z`（仿真区域尺寸） | `addfdtd` + `set("x span/y span/z span")` | > 0 | `addfdtd` |
| 仿真维度 | 2D/3D 选择 | `addfdtd` + `set("dimension",2)`（3D） | 仅允许 2D 或 3D 映射值 | `addfdtd` |
| 源配置 | 入射轴/方向/位置 | `addmode` + `set("injection axis")`、位置/跨度 | 轴值 ∈ {x,y,z} | `addmode` |
| 场监视器 | XY/XZ 场采样面 | `adddftmonitor` + `set("monitor type")` + span/pos | monitor type 合法枚举 | `adddftmonitor` |
| 端口/模式耦合 | 波导耦合测量（等价于 mode efficiency） | `addport`（FDTD ports 组） | 端口名称非空，模式索引 >= 1 | `addport (FDTD)` |
| 边界条件 | 各向边界策略（默认 PML） | FDTD solver 边界条件选项（PML/Symmetry/Periodic 等） | 只接受允许值 | `FDTD solver - Simulation Object` |
| 对称边界 | 对称/反对称 | `x/y/z min/max` 对称边界设置 | 与源极化一致 | `Symmetric and anti-symmetric BCs` |
| PML 参数 | 吸收边界层数与 profile | PML profile + layers | layers >= 8（最小测试建议） | `PML boundary conditions...` |

## 未核对项（禁止直接实现）

- `mode monitor` 到 Lumerical 的最佳等价对象选择（Port vs Mode expansion monitor）需在后续文档核对后冻结。
- 频带/离散频点采样与 Tidy3D `num_freqs` 的一一对应规则需补充。

## 当前冻结口径

- Step 3 仅完成参数映射与校验规则，不进入真实 FDTD 运行。
- 任何 Lumerical API 字段命名必须以官方文档页面为准，禁止臆测。

## 引用文档

- https://optics.ansys.com/hc/en-us/articles/360034924173-addfdtd-Script-command
- https://optics.ansys.com/hc/en-us/articles/36957320687763-adddftmonitor-Script-command
- https://optics.ansys.com/hc/en-us/articles/360034924353-addmode
- https://optics.ansys.com/hc/en-us/articles/360034924793-addport-FDTD-Script-command
- https://optics.ansys.com/hc/en-us/articles/360034382534-FDTD-solver-Simulation-Object
- https://optics.ansys.com/hc/en-us/articles/360034382694-Symmetric-and-anti-symmetric-BCs
- https://optics.ansys.com/hc/en-us/articles/360034382674-PML-boundary-conditions-in-FDTD-and-MODE
