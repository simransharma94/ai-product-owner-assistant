import os
import time
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


def get_llm():
    names = os.getenv(
        "GEMINI_MODELS",
        "gemini-3.8-flash,gemini-3.7-flash,gemini-3.6-flash,gemini-3.5-flash-lite",
    )
    llms = [
        ChatGoogleGenerativeAI(model=n.strip(), timeout=300, max_retries=1, max_output_tokens=32768)
        for n in names.split(",") if n.strip()
    ]
    return llms[0].with_fallbacks(llms[1:]) if len(llms) > 1 else llms[0]


def run_agent(system_prompt: str, human_prompt: str, **inputs) -> str:
    prompt = ChatPromptTemplate.from_messages(
        [("system", system_prompt), ("human", human_prompt)]
    )
    chain = prompt | get_llm()
    last_error = None
    for attempt in range(4):
        try:
            content = chain.invoke(inputs).content
            break
        except Exception as e:
            last_error = e
            time.sleep(15 * (attempt + 1))
    else:
        raise last_error
    if isinstance(content, list):
        content = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return content


def context(state: dict) -> str:
    return (
        f"Product name: {state.get('product_name') or 'Not given'}\n"
        f"Product type: {state.get('product_type') or 'Not given'}\n"
        f"Domain constraints: {state.get('domain_notes') or 'None'}"
    )