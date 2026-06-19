# test_server.py
from server import query_enterprise_knowledge

print("🤖 Testing MCP Tool directly via local function execution...")
print("-" * 50)

# Simulate an AI model asking a question
response = query_enterprise_knowledge(query="Sub1 routing filters")
print(response)