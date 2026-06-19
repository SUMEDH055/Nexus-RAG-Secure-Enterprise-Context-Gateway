import os
from mcp.server.fastmcp import FastMCP
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# 1. Initialize FastMCP Server
# This automatically handles the background protocol communication schemas
mcp = FastMCP("Nexus-RAG Gateway")

print("🧠 Loading local embedding models for the server runtime...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

print("💾 Connecting to local ChromaDB instance...")
db_directory = "chroma_db"
# Load the pre-existing database we populated during ingestion
db = Chroma(persist_directory=db_directory, embedding_function=embeddings)

# 2. Expose the Vector Search Engine as an MCP Tool
@mcp.tool()
def query_enterprise_knowledge(query: str, num_results: int = 3) -> str:
    """
    Searches the enterprise cloud architecture, networking, security, and monitoring guidelines 
    to retrieve verified context chunks for a given query.
    
    Args:
        query: The natural language search query or question about company policies/infrastructure.
        num_results: The total number of relevant text snippets to retrieve (defaults to 3).
    """
    print(f"🔍 MCP Tool Called with query: '{query}'")
    
    try:
        # Perform semantic similarity search in our vector database
        docs = db.similarity_search(query, k=num_results)
        
        if not docs:
            return "No matching enterprise standards found for this specific query."
            
        # Format the matching text blocks cleanly so the LLM can parse them easily
        formatted_context = []
        for i, doc in enumerate(docs, 1):
            source_file = doc.metadata.get("source", "Unknown Document")
            formatted_context.append(
                f"--- Context Snippet {i} [Source: {source_file}] ---\n"
                f"{doc.page_content}\n"
            )
            
        return "\n".join(formatted_context)
        
    except Exception as e:
        return f"Error executing secure database retrieval: {str(e)}"

if __name__ == "__main__":
    # Change from standard I/O to a live streamable local HTTP endpoint
    print("🌐 Launching Nexus-RAG Gateway over HTTP at http://localhost:8000/mcp ...")
    mcp.run(transport="streamable-http")