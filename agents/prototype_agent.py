import re
from llm import run_agent
from prompts.agent_prompts import PROTOTYPE_PROMPT


def _clean_html(text: str) -> str:
    m = re.search(r"```(?:html)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1)
    i = text.lower().find("<!doctype")
    return text[i:].strip() if i != -1 else text.strip()


def prototype_agent(state: dict) -> dict:
    out = run_agent(
        PROTOTYPE_PROMPT,
        "PRD:\n{prd}\n\nUser stories:\n{stories}"
        "\n\nPrevious prototype (if any):\n{prev}"
        "\n\nReview findings (if any):\n{review}"
        "\n\nFeedback to apply (if any):\n{fb}",
        prd=state["prd"],
        stories=state["stories"],
        prev=state.get("prototype", "None"),
        review=state.get("prototype_review", "None"),
        fb=state.get("prototype_feedback", "None"),
    )
    return {"prototype": _clean_html(out)}