"""Score every recipe 1-5 with the judge, then compare the judge with Chad's human scores.

    python3 score.py                     # auto: uses an API key if set, else the mock judge
    python3 score.py --provider mock     # offline pretend judge, no key needed
    python3 score.py --provider nvidia   # real judge (needs NVIDIA_API_KEY in your terminal)
    python3 score.py --show-prompt       # also print one full judge prompt
"""
import argparse
import json
from pathlib import Path

from llm import ask, pick_provider
from prompts import parse_json, score_prompt

DATA = Path(__file__).parent / "dataset.json"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--provider", help="mock | nvidia | openai | anthropic | mistral (default: auto)")
    p.add_argument("--show-prompt", action="store_true", help="print the first judge prompt")
    args = p.parse_args()

    provider = pick_provider(args.provider)
    recipes = json.loads(DATA.read_text())
    print(f"Judge: {provider}\n")
    print(f"{'#':>2}  Judge  Human  {'Recipe':<28} Judge's reason")
    print("-" * 100)

    pairs, ungraded = [], 0  # pairs = (judge score, human score)
    for i, recipe in enumerate(recipes, 1):
        prompt = score_prompt(recipe)
        if args.show_prompt:
            print(prompt + "\n" + "-" * 100)
            args.show_prompt = False
        verdict = parse_json(ask(prompt, provider))
        judge, human = verdict.get("score"), recipe.get("human_score")
        flag = "  <-- disagree" if judge and human and abs(judge - human) >= 2 else ""
        print(f"{i:>2}  {judge or '?':>5}  {human or '-':>5}  {recipe['title'][:28]:<28} "
              f"{verdict.get('reason', '')}{flag}")
        notes = "; ".join(recipe.get("known_issues") or []) or "none"
        print(f"{'':>18}Your known issues: {notes}")
        if human is None:
            ungraded += 1
        elif judge:
            pairs.append((judge, human))

    print()
    if ungraded:
        print(f"Note: {ungraded} of {len(recipes)} recipes have no human_score yet. Open dataset.json, "
              f"give each one a 1-5 score using rubric.txt, then run this again to see agreement.")
    if pairs:
        exact = sum(j == h for j, h in pairs)
        close = sum(abs(j - h) <= 1 for j, h in pairs)
        n = len(pairs)
        print(f"Agreement with humans: exact {exact}/{n} ({exact / n:.0%}), "
              f"within 1 point {close}/{n} ({close / n:.0%})")
    elif not ungraded:
        print("No scores to compare: the judge's replies could not be read.")


if __name__ == "__main__":
    main()
