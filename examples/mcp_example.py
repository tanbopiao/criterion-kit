"""criterion-kit MCP server example.

Spawns the criterion-kit MCP server over stdio and calls its tools:
build_criteria -> verify_artifact -> distill_failure.

Run:
    pip install criterion-kit mcp
    python examples/mcp_example.py
"""

import asyncio
import json

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> int:
    params = StdioServerParameters(command="criterion-kit-mcp")
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. set the ruler first: task -> acceptance criteria
            built = await session.call_tool(
                "build_criteria",
                {"task": "compute the sum: 2277", "output_path": "out.txt"},
            )
            criteria_text = built.content[0].text
            print("criteria:", criteria_text[:200], "...")

            criteria = json.loads(criteria_text)

            # 2. deliver the artifact on disk (the criteria expect out.txt)
            with open("out.txt", "w") as f:
                f.write("sum is 2277\n")

            # 3. verify the deliverable against the criteria
            verified = await session.call_tool(
                "verify_artifact",
                {
                    "criteria_json": criteria_text,
                    "artifact_path": criteria.get("output_path", "out.txt"),
                },
            )
            print("verdict:", verified.content[0].text[:400])

            # 4. (optional) distill a failure into a negative truth
            distilled = await session.call_tool(
                "distill_failure",
                {
                    "task": "compute the sum: 2277",
                    "mode": "wrong_result",
                    "symptom": "delivered 2278 instead of 2277",
                    "hypothesis": "off-by-one in the final sum",
                },
            )
            print("distilled:", distilled.content[0].text[:200])
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
