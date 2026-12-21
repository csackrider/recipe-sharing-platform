"""The judge's instructions. Edit these (and rubric.txt) to change how the judge behaves."""
import json
import re
from pathlib import Path

RUBRIC_FILE = Path(__file__).parent / "rubric.txt"

SCORE_PROMPT = """You are a strict, fair cookbook editor. Decide whether a home cook could make
this dish using only what is written in the recipe below.

Scorecard (rubric):
{rubric}

<recipe>
<title>{title}</title>
<details>Category: {category}; Difficulty: {difficulty}; Cooking time: {cooking_time} minutes</details>
<ingredients>
{ingredients}
</ingredients>
<instructions>
{instructions}
</instructions>
</recipe>

Think briefly, then end with ONE line of JSON exactly like:
{{"score": <1-5>, "reason": "<one short sentence naming the biggest problem, or 'No problems found.'>"}}"""


def score_prompt(recipe):
    # known_issues is Chad's answer key. It is deliberately NOT shown to the judge.
    return SCORE_PROMPT.format(
        rubric=RUBRIC_FILE.read_text().strip(),
        title=recipe["title"],
        category=recipe.get("category") or "none",
        difficulty=recipe["difficulty"],
        cooking_time=recipe["cooking_time"],
        ingredients="\n".join(f"- {i}" for i in recipe["ingredients"]),
        instructions=recipe["instructions"],
    )


def parse_json(text):
    """Grab the last {...} in the judge's reply (models like to chat before the JSON)."""
    matches = re.findall(r"\{.*?\}", text or "", re.DOTALL)
    for m in reversed(matches):
        try:
            return json.loads(m)
        except json.JSONDecodeError:
            continue
    return {"score": None, "reason": f"Could not parse: {(text or '')[:60]!r}"}
