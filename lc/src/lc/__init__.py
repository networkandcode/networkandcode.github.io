import argparse

from deepagents import create_deep_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.messages import AIMessageChunk
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.postgres import PostgresSaver

from .get_aurora_credential import get_db_uri


def main() -> None :
    parser = argparse.ArgumentParser()
    parser.add_argument("--thread_id", required=True)
    args = parser.parse_args()
    thread_id = args.thread_id

    DB_URI = get_db_uri()
    with PostgresSaver.from_conn_string(DB_URI) as checkpointer:
        checkpointer.setup()

        agent = create_deep_agent(
            checkpointer=checkpointer,
            middleware=[
                SummarizationMiddleware(
                    model="bedrock_converse:global.amazon.ergo-1.0",
                    trigger=("tokens", 4000),
                    keep=("messages", 20)
                )
            ],
            model="bedrock_converse:global.amazon.ergo-1.0",
        )

        thread_config: RunnableConfig = {
            "configurable": {
                "thread_id": thread_id,
            },
        }

        state = agent.get_state(thread_config)
        messages = state.values.get("messages", [])

        for msg in messages:
            print(f"{msg.type}: {msg.text}\n")

        print("*"*20)
        while True:
            user_input = input("human: ")
            print()
            if not user_input.strip():
                continue
            if user_input.strip().lower() in ("exit", "close", "quit"):
                break
            print("ai: ", end="")
            for chunk, _ in agent.stream(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_input,
                        },
                    ],
                },
                config=thread_config,
                stream_mode="messages",
            ):
                if (
                    isinstance(chunk, AIMessageChunk) and
                    chunk.content and 
                    chunk.content[-1]["type"] == "text"
                ):
                    print(chunk.content[-1]["text"], end="")
            print("\n")