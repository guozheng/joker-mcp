import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="meowfact-mcp")

@mcp.tool()
async def meowfact() -> str:
    """Get a random cat fact."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("https://meowfacts.herokuapp.com/", headers={"Accept": "application/json"})
            response.raise_for_status()
            data = response.json()
            return data["data"][0]
    except Exception as e:
        return f"Error fetching cat fact: {e}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8888)