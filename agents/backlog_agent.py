from llm import run_agent, context
from prompts.agent_prompts import BACKLOG_PROMPT


def backlog_agent(state: dict) -> dict:
    out = run_agent(
        BACKLOG_PROMPT,
        "Product context:\n{ctx}\n\nApproved user stories:\n{stories}",
        ctx=context(state), stories=state["stories"],
    )
    return {"backlog": out}