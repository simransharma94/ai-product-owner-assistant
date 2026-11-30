from llm import run_agent
from prompts.agent_prompts import PROTOTYPE_REVIEW_PROMPT


def review_agent(state: dict) -> dict:
    out = run_agent(
        PROTOTYPE_REVIEW_PROMPT,
        "PRD:\n{prd}\n\nUser stories:\n{stories}\n\nPrototype HTML:\n{html}",
        prd=state["prd"], stories=state["stories"], html=state["prototype"],
    )
    return {"prototype_review": out}