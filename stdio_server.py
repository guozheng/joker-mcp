from os import name
import asyncio
import pathlib

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="joker-mcp")

@mcp.resource("file://resources/readme.txt")
def get_readme() -> str:
    """Read the server's readme file."""
    readme_path = pathlib.Path(__file__).parent / "resources" / "readme.txt"
    try:
        return readme_path.read_text()
    except Exception as e:
        return f"Error reading readme: {e}"


@mcp.prompt(name="write_joke", description="Write a joke about a topic.")
def write_joke(topic: str = "technology") -> str:
    """Create a prompt to write a joke about a topic."""
    return (
        f"You are a standup comedian. Use the `get_joke` tool to fetch "
        f"some jokes about {topic}. Then, write a short, funny standup "
        f"routine integrating these jokes."
    )


async def get_joke_with_topic(topic: str) -> str:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"https://icanhazdadjoke.com/search?term={topic}",
                                      headers={"Accept": "application/json"})
            response.raise_for_status()
            return response.json()["joke"]
    except httpx.RequestError as e:
        return f"Error fetching joke: {e}"

async def get_joke_random() -> str:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("https://icanhazdadjoke.com",
                                      headers={"Accept": "application/json"})
            response.raise_for_status()
            return response.json()["joke"]
    except httpx.RequestError as e:
        return f"Error fetching joke: {e}"

@mcp.tool()
async def get_joke(topic: str | None = None) -> str:
    """
    Get a joke. 
    
    Args:
        topic (str | None): The topic of the joke. If None, a random joke will be returned.
    """
    if topic:
        return await get_joke_with_topic(topic)
    else:
        return await get_joke_random()


if __name__ == "__main__":
    mcp.run()
