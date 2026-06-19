import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def main():
    # Connect directly to our running enterprise HTTP gateway
    server_url = "http://127.0.0.1:8000/mcp"
    print(f"🔗 Connecting to MCP Server at {server_url}...")
    
    async with streamablehttp_client(server_url) as (read, write, get_session_id):
        async with ClientSession(read, write) as session:
            # Initialize protocol session handshake
            await session.initialize()
            
            # 1. Discover what tools our server offers
            tools_response = await session.list_tools()
            print("\n🛠️ Discovered Available Tools:")
            for tool in tools_response.tools:
                print(f" - {tool.name}: {tool.description}")
            
            # 2. Invoke the tool safely over HTTP
            user_question = "What are the routing filter guidelines for Sub1?"
            print(f"\n🤖 AI Client calling tool with question: '{user_question}'")
            
            result = await session.call_tool(
                "query_enterprise_knowledge", 
                arguments={"query": user_question}
            )
            
            print("\n📥 Retrieved Data Payload from Vector DB:")
            print("-" * 60)
            # Pull text from the server content payload response
            print(result.content[0].text)
            print("-" * 60)

if __name__ == "__main__":
    asyncio.run(main())