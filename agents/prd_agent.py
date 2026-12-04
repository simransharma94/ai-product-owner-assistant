from llm import run_agent, context
from prompts.agent_prompts import PRD_PROMPT
from export import format_stories


def prd_agent(state: dict) -> dict:
    template = run_agent(
        PRD_PROMPT,
        "Product context:\n{ctx}\n\nRequirement:\n{req}\n\nAnalysis:\n{analysis}\n\nStories:\n{stories}"
        "\n\nBacklog:\n{backlog}\n\nPrevious PRD (if any):\n{prev}"
        "\n\nProduct Owner feedback on the PRD (if any):\n{fb}",
        ctx=context(state), req=state["requirement"], analysis=state["analysis"],
        stories=state["stories"], backlog=state["backlog"],
        prev=state.get("prd_template", "None"), fb=state.get("prd_feedback", "None"),
    )
    if "[[USER_STORIES]]" not in template:
        template += "\n\n## 10. User Stories with Acceptance Criteria\n[[USER_STORIES]]"
    prd = template.replace("[[USER_STORIES]]", format_stories(state["stories"]))
    return {"prd": prd, "prd_template": template}