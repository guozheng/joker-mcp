# Joker MCP

A Model Context Protocol (MCP) server that provides dad jokes! Built using `FastMCP`, this server allows AI assistants to fetch jokes, read server resources, and generate standup comedy routines.

## Features

This server provides the following MCP features:

### 🛠️ Tools
- **`get_joke`**: Fetch a dad joke from the `icanhazdadjoke` API.
  - Arguments:
    - `topic` (string, optional): A specific topic to get a joke about. If not provided, returns a random dad joke.

### 📄 Resources
- **`file://resources/readme.txt`**: A brief internal readme file about the server.

### 📝 Prompts
- **`write_standup_routine`**: A prompt template that instructs the AI assistant to act as a standup comedian and draft a comedy routine based on a specific `topic` using the `get_joke` tool.

## Installation

Ensure you have Python 3.12+ installed. 

This project uses `uv` or `pip` for dependency management. 

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -r pyproject.toml
```

## Running the Server

You can run the MCP server directly using python:

python server.py
```

## Included Clients

This project includes two test clients to demonstrate how to connect to the MCP server.

### 1. Basic STDIO Client (`stdio_client.py`)
A simple script that connects to the server, lists the available resources/prompts/tools, and executes a test tool call.

```bash
uv run stdio_client.py
```

### 2. Gemini Interactive Client (`gemini_client.py`)
An interactive CLI chatbot powered by Google Gemini. This client gives the LLM access to the MCP server's tools, allowing you to ask for jokes naturally.

**Setup:**
1. Install the required dependencies (if you haven't already):
   ```bash
   uv add google-genai python-dotenv
   ```
2. Create a `.env` file in the project root and add your Gemini API key:
   ```env
   GEMINI_API_KEY="your_api_key_here"
   ```

**Run the interactive client:**
```bash
uv run gemini_client.py
```

## Debugging and Testing

The easiest way to debug and test your MCP server is to use the built-in MCP Inspector. The Inspector provides an interactive web UI where you can manually test tools, read resources, and evaluate prompts without needing a full client integration.

Run the inspector using `uv`:

```bash
uv run mcp dev server.py
```

This will start the server and output a local URL (typically `http://localhost:5173`). Open that URL in your web browser to interact directly with the `joker-mcp` server. From the Inspector UI, you can:
- **Test Tools**: Execute `get_joke` with or without a topic to ensure the dad joke API is responding correctly.
- **View Resources**: Read the contents of the `file://resources/readme.txt` resource.
- **Evaluate Prompts**: Run the `write_joke` prompt to see the exact instructions that would be sent to an LLM.


## Integration

To integrate this server into an MCP-compatible client (like Claude Desktop), add it to your client configuration:

```json
{
  "mcpServers": {
    "joker-mcp": {
      "command": "python",
      "args": ["/absolute/path/to/joker-mcp/server.py"]
    }
  }
}
```

## APIs Used

- [icanhazdadjoke](https://icanhazdadjoke.com/api) - Used for fetching the dad jokes.

### API Examples

**Fetch a random joke:**
```bash
curl -H "Accept: application/json" https://icanhazdadjoke.com/
```
*Sample Response:*
```json
{
  "id": "R7UfaahVfFd",
  "joke": "My dog used to chase people on a bike a lot. It got so bad I had to take his bike away.",
  "status": 200
}
```

**Search for a joke by topic:**
```bash
curl -H "Accept: application/json" "https://icanhazdadjoke.com/search?term=technology"
```
*Sample Response:*
```json
{
  "current_page": 1,
  "limit": 20,
  "next_page": 1,
  "previous_page": 1,
  "results": [
    {
      "id": "1wXgVvq512g",
      "joke": "I invented a new word! Plagiarism!"
    }
  ],
  "search_term": "technology",
  "status": 200,
  "total_jokes": 1,
  "total_pages": 1
}
```
