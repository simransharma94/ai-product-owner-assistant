from llm import run_agent
from prompts.agent_prompts import REQUIREMENT_PROMPT

def requirement_agent(state: dict) -> dict:
    out = run_agent(REQUIREMENT_PROMPT, "Business requirement:\n{req}", req=state["requirement"])
    return {"analysis": out}