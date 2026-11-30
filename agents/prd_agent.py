from llm import run_agent
from prompts.agent_prompts import PRD_PROMPT


def prd_agent(state: dict) -> dict:
    out = run_agent(
        PRD_PROMPT,
        "Requirement:\n{req}\n\nAnalysis:\n{analysis}\n\nStories:\n{stories}\n\nBacklog:\n{backlog}"
        "\n\nPrevious PRD (if any):\n{prev}\n\nProduct Owner feedback on the PRD (if any):\n{fb}",
        req=state["requirement"], analysis=state["analysis"],
        stories=state["stories"], backlog=state["backlog"],
        prev=state.get("prd", "None"), fb=state.get("prd_feedback", "None"),
    )
    return {"prd": out}