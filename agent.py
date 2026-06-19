import asyncio
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

# 1. Load the variable keys directly from your local .env file
load_dotenv()

# Extract and verify the key exists
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("❌ Error: GEMINI_API_KEY not found in your .env file!")

# Initialize the Gemini Client with your specific API Key
ai = genai.Client(api_key=api_key)

async def get_enterprise_context(user_query: str) -> str:
    """Connects to the running MCP server over HTTP and fetches context chunks."""
    server_url = "http://127.0.0.1:8000/mcp"
    try:
        async with streamablehttp_client(server_url) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # Execute our tool via MCP
                result = await session.call_tool(
                    "query_enterprise_knowledge", 
                    arguments={"query": user_query}
                )
                return result.content[0].text
    except Exception as e:
        return f"Could not connect to MCP Knowledge Gateway: {e}"

async def main():
    print("🤖 Welcome to the Nexus-RAG Enterprise Assistant!")
    print("--------------------------------------------------")
    
    # The user's complex business question
    user_question = "How should I configure the message routing filters for our Sub1 finance subscription, and what consistency level should I use for a profile catalog?"
    print(f"👤 User Question: {user_question}\n")
    
    print("🔍 Step 1: Querying local MCP Server for secure context...")
    retrieved_context = await get_enterprise_context(user_question)
    
    print("🧠 Step 2: Injecting context into Gemini and generating grounded response...")
    
    system_prompt = (
        "You are an expert Enterprise Cloud Architect. You must answer the user's questions "
        "using ONLY the verified corporate standards provided in the Context section below. "
        "If the answer cannot be found in the context, politely state that you do not have "
        "the internal documentation for it."
    )
    
    full_prompt = f"Context:\n{retrieved_context}\n\nQuestion: {user_question}"
    
    # Use gemini-2.5-flash as our core agentic model
    response = ai.models.generate_content(
        model='gemini-2.5-flash',
        contents=full_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.2
        )
    )
    
    print("\n✨ Grounded Agent Response:")
    print("=" * 60)
    print(response.text)
    print("=" * 60)

if __name__ == "__main__":
    # Ensure your server.py is running in another terminal before executing this!
    asyncio.run(main())