import re
from llm import run_agent, context
from prompts.agent_prompts import STORY_LIST_PROMPT, AC_PROMPT


def _split(text: str) -> list[str]:
    parts = re.split(r"(?m)^(?=\W*US\d+\s*[–-])", text)
    return [p.strip() for p in parts if re.match(r"\W*US\d+\s*[–-]", p.strip())]


def user_story_agent(state: dict) -> dict:
    story_list = run_agent(
        STORY_LIST_PROMPT,
        "Product context:\n{ctx}\n\nRequirement analysis:\n{analysis}"
        "\n\nPrevious stories (if any):\n{stories}\n\nProduct Owner feedback (if any):\n{feedback}",
        ctx=context(state), analysis=state["analysis"],
        stories=state.get("stories", "None"), feedback=state.get("feedback", "None"),
    )
    stories = _split(story_list)
    if not stories:
        return {"stories": story_list}
    done = []
    for i in range(0, len(stories), 3):
        batch = "\n\n".join(stories[i:i + 3])
        done.append(run_agent(AC_PROMPT, "User stories:\n{batch}", batch=batch))
    return {"stories": "\n\n".join(done)}