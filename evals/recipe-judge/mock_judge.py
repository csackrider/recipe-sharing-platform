"""A pretend judge that needs no API key. It is NOT smart: like a judge who only ticks boxes on a
checklist, it runs a few simple text checks and takes off a point for each one that fails.
It can't notice things like a missing rice or a 10-minute turkey; that's what the real judge is for."""
import json
import re

VAGUE = ("until done", "mix everything", "as needed", "some ", "a bit")
SPAM = ("http", "www.", "click", "buy now", "discount")
NO_AMOUNT_OK = ("to taste", "optional")


def _tag(prompt, name):
    m = re.search(rf"<{name}>(.*?)</{name}>", prompt, re.DOTALL)
    return m.group(1).strip() if m else ""


def _judge(prompt):
    ingredients = [line[2:] for line in _tag(prompt, "ingredients").splitlines() if line.startswith("- ")]
    steps = _tag(prompt, "instructions")
    text = (" ".join(ingredients) + " " + steps).lower()

    if any(word in text for word in SPAM):
        return 1, "Looks like spam (links or sales words)."

    problems = []
    no_amount = [i for i in ingredients
                 if not re.search(r"\d", i) and not any(ok in i.lower() for ok in NO_AMOUNT_OK)]
    if no_amount:
        problems.append(f"{len(no_amount)}/{len(ingredients)} ingredients have no amount (e.g. '{no_amount[0]}')")
        if len(no_amount) > len(ingredients) / 2:
            problems.append("most amounts are missing")
    vague = [v.strip() for v in VAGUE if v in steps.lower()]
    if vague:
        problems.append(f"vague step ('{vague[0]}')")
    step_count = len([s for s in re.split(r"[\n.]+", steps) if s.strip()])
    if step_count < 3:
        problems.append(f"only {step_count} step(s)")

    score = max(1, 5 - len(problems))
    return score, ("; ".join(problems).capitalize() + ".") if problems else "Passed all checklist checks."


def mock_reply(prompt):
    score, reason = _judge(prompt)
    return "Mock judge thinking...\n" + json.dumps({"score": score, "reason": reason})
