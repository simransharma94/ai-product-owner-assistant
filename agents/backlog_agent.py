from llm import run_agent
from prompts.agent_prompts import BACKLOG_PROMPT

def backlog_agent(state: dict) -> dict:
    out = run_agent(BACKLOG_PROMPT, "Approved user stories:\n{stories}", stories=state["stories"])
    return {"backlog": out}