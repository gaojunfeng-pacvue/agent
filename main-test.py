
from utils.llm import chat_model
from agent.talkagent import chat_loop
import asyncio
def main():
    print("Hello from agent!")
   


if __name__ == "__main__":
    asyncio.run(chat_loop())