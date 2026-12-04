from llm import run_agent, context
from prompts.agent_prompts import REQUIREMENT_PROMPT


def requirement_agent(state: dict) -> dict:
    out = run_agent(
        REQUIREMENT_PROMPT,
        "Product context:\n{ctx}\n\nBusiness requirement:\n{req}",
        ctx=context(state), req=state["requirement"],
    )
    return {"analysis": out}