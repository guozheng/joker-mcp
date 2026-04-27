import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="uv",
    args=["run", "--with", "mcp", "mcp", "run", "server.py"],
)

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            print("Client Session Initialized")
            await session.initialize()
            
            print("Listing Resources")
            resources = await session.list_resources()
            print(f"Resources: {resources}")
            for r in resources.resources:
                print(r.uri)
                resource = await session.read_resource(r.uri)
                print(resource)

            print("Listing Prompts")
            prompts = await session.list_prompts()
            print(f"Prompts: {prompts}")
            for p in prompts.prompts:
                print(p)

            print("Listing Tools")
            tools = await session.list_tools()
            print(f"Tools: {tools}")

            print("Running Joker Tool: topic=computer")
            joke = await session.call_tool("get_joke", arguments={"topic": "programming"})
            print(f"Joke: {joke}")

            print("Running Joker Tool: no topic")
            joke = await session.call_tool("get_joke", arguments={"topic": None})
            print(f"Joke: {joke}")

            

if __name__ == "__main__":
    asyncio.run(main())