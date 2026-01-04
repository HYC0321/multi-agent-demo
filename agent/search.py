from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from llm import model

url = ''
TOKEN = ''

search_client = MultiServerMCPClient(
    {
        "other_search": {
                "url": url,
                "headers": {
                    "Authorization": f"Bearer {TOKEN}"
                },
                "transport": "sse"
        }
    }
)

search_tools = search_client.get_tools()

search_agent = create_agent(
    model,
    search_tools,
    name="search_assistant",
    system_prompt="你是一个能搜索各种信息的助手。"
)