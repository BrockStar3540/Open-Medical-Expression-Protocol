"""Test the local process using an actual MCP client."""

import asyncio, sys, json, os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    entry = StdioServerParameters(
        command=sys.executable,
        args=["-m", "omep_dictionary", "serve"],
        env={**os.environ},
    )
    async with stdio_client(entry) as (r, w):
        async with ClientSession(r, w) as c:
            await c.initialize()
            assert len((await c.list_tools()).tools) == 6
            a = await c.read_resource("omep://about")
            assert json.loads(a.contents[0].text)["role"] == "master"
            response = await c.call_tool("omep_about", {"language": "ar"})
            assert response.structuredContent["role"] == "overlay"
            req = {
                "source": "en",
                "target": "es",
                "items": [dict(id="a", text="headache")],
            }
            t = await c.call_tool("translate_medical_terms", {"request": req})
            assert t.structuredContent["text"] == "dolor de cabeza"
            t = await c.call_tool(
                "check_medical_translation",
                {"request": req, "proposed": [dict(id="a", text="asma")]},
            )
            assert t.structuredContent["status"] == "hold"
            r = dict(
                origin=dict(source="demo", release="1", id="sample"),
                items=[
                    dict(id="a", concept="pain", qualifier="reported"),
                    dict(id="b", concept="pain", qualifier="denied"),
                    dict(id="k", concept="knee", qualifier="left"),
                    dict(id="e", concept="elbow", qualifier="right"),
                ],
                links=[
                    dict(subject="a", predicate="located_at", target="k"),
                    dict(subject="b", predicate="located_at", target="e"),
                ],
            )
            packet = (
                await c.call_tool("express_medical_record", {"record": r})
            ).structuredContent
            view = (
                await c.call_tool(
                    "render_medical_expression", {"packet": packet, "language": "es"}
                )
            ).structuredContent
            assert view["expression"] == packet and view["status"] == "needs_review"
            r["links"][0]["target"], r["links"][1]["target"] = "e", "k"
            changed = (
                await c.call_tool("express_medical_record", {"record": r})
            ).structuredContent
            for candidate, want in [
                (view["expression"], "matched_for_review"),
                (changed, "hold"),
            ]:
                check = await c.call_tool(
                    "compare_medical_expressions",
                    {"trusted": packet, "candidate": candidate},
                )
                assert check.structuredContent["status"] == want
            print("MCP resource and six tools passed, including changed site links")


asyncio.run(check())
