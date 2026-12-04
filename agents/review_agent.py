from llm import run_agent
from prompts.agent_prompts import PROTOTYPE_REVIEW_PROMPT


def review_agent(state: dict) -> dict:
    out = run_agent(
        PROTOTYPE_REVIEW_PROMPT,
        "PRD:\n{prd}\n\nUser stories:\n{stories}\n\nPrototype parts:\n{parts}",
        prd=state["prd"], stories=state["stories"], parts=state["prototype_parts"],
    )
    return {"prototype_review": out}