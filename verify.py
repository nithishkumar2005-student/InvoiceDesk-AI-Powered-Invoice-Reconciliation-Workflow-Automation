import sys,asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def verify():
    config=StdioServerParameters(command=sys.executable,args=[str(Path(__file__).with_name("bridge.py").resolve())])
    async with stdio_client(config) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            names={x.name for x in (await session.list_tools()).tools}
            assert names=={"invoice_summary","list_exceptions","explain_line"}
            for tool,args,expected in [("invoice_summary",{},'"total"'),("list_exceptions",{},"Duplicate invoice"),("explain_line",{"line":3},"Receipt quantity mismatch")]:
                result=await session.call_tool(tool,args)
                assert not result.isError and expected in str([x.text for x in result.content]),result
                print(tool,"passed")
if __name__=="__main__":
    asyncio.run(verify())
