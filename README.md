# InverseDesign-GratingCoupler

本项目将 `Autograd16BilayerCoupler` 的核心流程迁移为 Lumerical FDTD 可执行的分阶段 Pipeline，覆盖：

- 参数读取与校验
- 静态仿真
- 目标函数前向计算
- 制造约束
- 最小优化器
- 绘图输出
- GDS 导出
- 端到端编排与验收

## 可运行环境

- 操作系统：Windows 10/11（已在本项目目录验证）
- Python：3.12（当前 `.venv`）
- 包管理：`pip`（建议在虚拟环境中安装）
- 可选商业依赖：Ansys Lumerical FDTD（用于真实后端/原生 GDS 导出）

说明：

- 在没有可用 Lumerical license messaging 时，GDS 导出会回退到本地最小 Python 写出后端，保证最小链路可跑通。
- 如果你要做真实仿真，请在配置中提供可用的 `backend.lumapi_path` 和有效许可证环境。

## 安装

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 运行方式

### 1. 运行 Step10 最小端到端

```powershell
.venv\Scripts\python.exe -m src.pipeline.main --stage step10 --config artifacts/runs/step10-minimal.json --run-id smoke-step10
```

输出物示例：

- 日志：`artifacts/logs/smoke-step10.log`
- 运行清单：`artifacts/runs/smoke-step10/manifest.json`
- 端到端元数据：`artifacts/runs/smoke-step10/step10_metadata.json`
- 图像：`artifacts/figures/smoke-step10__*.png`
- GDS：`artifacts/gds/smoke-step10.gds`

### 2. 运行 Step12 验收用最小链路

```powershell
.venv\Scripts\python.exe -m src.pipeline.main --stage step10 --config artifacts/runs/step10-minimal.json --run-id smoke-step12
```

### 3. 运行自动化测试基线

```powershell
.venv\Scripts\python.exe -m pytest tests/unit tests/integration -q
```

## 关键目录

- `src/config/`：参数校验与映射规则
- `src/backend/`：Lumerical 最小/真实后端封装
- `src/optimizer/`：目标函数、约束与优化器
- `src/postprocess/`：绘图与 GDS 导出
- `src/pipeline/`：分阶段和端到端编排入口
- `artifacts/`：日志、图像、GDS、run 快照
- `memory-bank/`：PRD、实施计划、进度、架构说明

## 验收与交付记录

- Step12 验收报告：`docs/step12-acceptance-report.md`
- Step12 pytest 报告：`artifacts/logs/step12-pytest.txt`
