# Runnable examples

Each example is self-contained and runs against the installed package
(`pip install criterion-kit`).

| File | What it shows |
| --- | --- |
| [mcp_example.py](mcp_example.py) | Call the MCP server over stdio: build criteria -> verify artifact -> distill failure. |
| [rest_example.py](rest_example.py) | Call the REST facade (`POST /v1/verify`) with real API-key auth and audit log. |
| [embodied/grasp_example.py](embodied/grasp_example.py) | Robot grasp: displacement threshold, grip-force hard limit, drop-event evidence. |
| [embodied/navigation_example.py](embodied/navigation_example.py) | Mobile navigation: arrival radius, collision-free rule, time budget. |
| [embodied/manipulation_example.py](embodied/manipulation_example.py) | Drawer manipulation: completion degree, process safety, end state. |

## Embodied examples (software-simulated)

The three `embodied/` examples show how to write acceptance criteria for
physical tasks -- continuous thresholds (displacement, force, time), hard
safety constraints (any violation fails the whole task), and evidence read
from an on-disk log instead of the agent's verbal claim. They run on plain
JSON files that simulate sensor logs, so no robot or simulator is needed:

```bash
python examples/embodied/grasp_example.py
python examples/embodied/navigation_example.py
python examples/embodied/manipulation_example.py
```

To connect a real robot or simulator, keep the criteria unchanged and replace
the JSON data source with your own sensor/recorder output (same fields).

## 具身示例（纯软件模拟）

`embodied/` 三个示例演示如何给物理任务写验收判据：连续量阈值（位移、力、时间）、
安全硬约束（任一越界即整体打回）、以及只认落盘日志不认口头声称。示例用 JSON 文件
模拟传感器日志，无需真实机器人或仿真环境即可运行；接入真实机器人时保持判据不变，
把 JSON 数据源换成你自己的传感器/记录器输出（字段一致）即可。
