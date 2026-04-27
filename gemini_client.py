import asyncio
import os
import sys

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("Please install the google-genai SDK first:")
    print("uv add google-genai  # or pip install google-genai")
    sys.exit(1)

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Define the server parameters
server_params = StdioServerParameters(
    command="uv",
    args=["run", "--with", "mcp", "mcp", "run", "server.py"],
)

def mcp_schema_to_gemini_schema(schema_dict: dict) -> types.Schema:
    """Convert JSON schema from MCP into Gemini Schema type."""
    stype = schema_dict.get("type", "string").upper()
    try:
        gemini_type = getattr(types.Type, stype)
    except AttributeError:
        gemini_type = types.Type.STRING
        
    schema = types.Schema(
        type=gemini_type,
        description=schema_dict.get("description", "")
    )
    
    if gemini_type == types.Type.OBJECT:
        properties = {}
        for prop_name, prop_info in schema_dict.get("properties", {}).items():
            properties[prop_name] = mcp_schema_to_gemini_schema(prop_info)
        if properties:
            schema.properties = properties
        if "required" in schema_dict:
            schema.required = schema_dict["required"]
            
    elif gemini_type == types.Type.ARRAY:
        if "items" in schema_dict:
            schema.items = mcp_schema_to_gemini_schema(schema_dict["items"])
            
    return schema

def mcp_tool_to_gemini_tool(mcp_tool) -> types.Tool:
    """Wrap an MCP tool as a Gemini Tool."""
    func_decl = types.FunctionDeclaration(
        name=mcp_tool.name,
        description=mcp_tool.description or "",
        parameters=mcp_schema_to_gemini_schema(mcp_tool.inputSchema)
    )
    return types.Tool(function_declarations=[func_decl])

from dotenv import load_dotenv

async def main():
    load_dotenv()
    
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY environment variable is not set.")
        return

    # Initialize Gemini async client
    genai_client = genai.Client()
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            print("Connecting to MCP server...")
            await session.initialize()
            print("Connected to MCP server.")
            
            # Get tools from MCP
            tools_response = await session.list_tools()
            mcp_tools = tools_response.tools
            
            if not mcp_tools:
                print("No tools found on the MCP server.")
                gemini_tools = None
            else:
                gemini_tools = [mcp_tool_to_gemini_tool(t) for t in mcp_tools]
                print(f"Loaded {len(mcp_tools)} tools from MCP:")
                for t in mcp_tools:
                    print(f" - {t.name}: {t.description}")
            
            # Initialize chat
            chat = genai_client.aio.chats.create(
                model="gemini-2.5-flash",
                config=types.GenerateContentConfig(
                    tools=gemini_tools,
                    system_instruction="You are a helpful assistant that uses tools to answer user questions."
                ) if gemini_tools else None
            )
            
            print("\nInteractive CLI ready. Type 'quit' to exit.")
            while True:
                # Using sys.stdout and sys.stdin directly to avoid blocking issues
                sys.stdout.write("\nYou: ")
                sys.stdout.flush()
                try:
                    user_input = await asyncio.to_thread(sys.stdin.readline)
                    if not user_input:
                        break
                    user_input = user_input.strip()
                except (EOFError, KeyboardInterrupt):
                    break
                    
                if user_input.lower() in ("quit", "exit"):
                    print("Goodbye!")
                    break
                if not user_input:
                    continue
                
                # Send message to Gemini
                try:
                    response = await chat.send_message(user_input)
                except Exception as e:
                    print(f"Error communicating with Gemini: {e}")
                    continue
                
                # Handle tool calls
                while response.function_calls:
                    function_parts = []
                    for fn_call in response.function_calls:
                        print(f"-> Calling tool: {fn_call.name}({fn_call.args})")
                        try:
                            # Execute the tool
                            # Note: args might be a dict or an object depending on the SDK version
                            # We can convert it to a dict if needed.
                            args_dict = getattr(fn_call.args, "__dict__", fn_call.args) if fn_call.args else {}
                            if not isinstance(args_dict, dict):
                                # It could be a Struct or a dict. Let's make sure it's a dict.
                                try:
                                    args_dict = dict(args_dict)
                                except TypeError:
                                    args_dict = {}

                            result = await session.call_tool(
                                fn_call.name, 
                                arguments=args_dict
                            )
                            # Format result
                            content = []
                            for c in result.content:
                                if c.type == "text":
                                    content.append(c.text)
                            
                            fn_res = types.FunctionResponse(
                                name=fn_call.name,
                                response={"result": "\n".join(content)}
                            )
                        except Exception as e:
                            print(f"-> Tool call failed: {e}")
                            fn_res = types.FunctionResponse(
                                name=fn_call.name,
                                response={"error": str(e)}
                            )
                        
                        function_parts.append(types.Part(function_response=fn_res))
                    
                    # Send tool results back to Gemini
                    try:
                        response = await chat.send_message(function_parts)
                    except Exception as e:
                        print(f"Error sending tool results back: {e}")
                        break
                        
                # Print final text response
                if response.text:
                    print(f"\nGemini:\n{response.text}")

if __name__ == "__main__":
    asyncio.run(main())
