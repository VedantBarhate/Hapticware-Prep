from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENROUTER_BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)

MODEL = os.getenv("OPENROUTER_MODEL")


def generate_health_summary(status_logs: list[str]) -> str:
    """
    Takes a list of status strings and returns a one-line health summary.
    """

    if not status_logs:
        return "No status data available."

    log_text = " -> ".join(status_logs)

    system_prompt = """
You are an AI system that analyzes agent status logs and generates concise health summaries.

Rules:
- Output must be ONE line only
- Max 20 words
- Must mention current state
- Highlight instability or failures if present
- Prefer clarity over creativity

Examples:

Input: running -> running -> running
Output: Agent is stable and continuously running.

Input: running -> error -> running
Output: Agent had a failure but recovered and is currently running.

Input: running -> error -> stopped
Output: Agent experienced failure and is currently stopped.

Input: running -> running -> stopped
Output: Agent was stable but is now stopped.

Input: error -> error -> error
Output: Agent is unstable with repeated failures and currently in error state.
"""

    user_prompt = f"""
Input: {log_text}
Output:
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,  # even more deterministic now
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("LLM error:", e)
        return "Health summary unavailable."