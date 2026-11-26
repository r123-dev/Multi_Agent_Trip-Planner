import asyncio
from pathlib import Path
import sys
import uuid
from dotenv import load_dotenv
load_dotenv("secrets.env", override=True)

sys.path.append(str(Path.cwd() / "src"))

from langchain_core.messages import HumanMessage
from src.agents.graph import build_graph


async def main():
    print("🚀 Initializing MCP servers and building graph once...")
    
    graph = await build_graph()

    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit":18}

    print("⚡ Interactive session started. Type 'exit' to quit.\n")

    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break

        
        initial_state = {"messages": [HumanMessage(content=user_input)]}
        
        final_state = await graph.ainvoke(initial_state, config=config)

        print(f"\nAgent: {final_state['messages'][-1].content}\n")

if __name__ == "__main__":
    asyncio.run(main())