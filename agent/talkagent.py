import sys, httpx
from pydantic_ai import Agent, RunContext
from utils.llm import chat_model

agent = Agent(
    model=chat_model,
    system_prompt=("你是一个用中文交流的对话机器人，回答简洁、准确"),
)

@agent.tool
def fetch(ctx: RunContext[None], url: str) -> str:
    with httpx.Client(timeout=10) as client:
        r = client.get(url); r.raise_for_status()
        return r.text[:800]

def _extract_text(res) -> str:
    """兼容不同版本的 AgentRunResult 结构，尽量拿到最终文本。"""
    # 常见字段兜底
    for name in ("data", "output", "text", "content", "result"):
        if hasattr(res, name):
            v = getattr(res, name)
            if isinstance(v, str) and v:
                return v
    # 单条消息字段
    for name in ("message", "final_message"):
        if hasattr(res, name):
            msg = getattr(res, name)
            if hasattr(msg, "content") and isinstance(msg.content, str):
                return msg.content
            if hasattr(msg, "text") and isinstance(msg.text, str):
                return msg.text
    # 消息列表（找最后一条助手消息）
    msgs = getattr(res, "messages", None) or getattr(res, "all_messages", None)
    if msgs:
        for m in reversed(msgs):
            content = getattr(m, "content", None) or getattr(m, "text", None)
            if isinstance(content, str) and content:
                return content
    # 实在没有，退化为字符串化
    return str(res)

def chat_once(user_input: str) -> str:
    res = agent.run_sync(user_input)   # ✅ 同步方式
    return _extract_text(res)



def chat_loop() -> None:
    print("✅ 模型已就绪：GPT-4.1-mini")
    print("输入你的问题，输入 'exit' 退出。")
    while True:
        try:
            q = input("你：").strip()
            if q.lower() in {"exit", "quit", "q"}:
                print("再见！"); break
            if not q:
                continue
            print("机器人：", chat_once(q))
        except KeyboardInterrupt:
            print("\n已中断。"); break
        except Exception as e:
            print(f"⚠️ 出错：{e}", file=sys.stderr)