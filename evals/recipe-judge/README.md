# Recipe judge (offline eval)

A cooking contest for recipes people post. The **judge** (an LLM) reads each recipe and scores it 1–5
with the **scorecard** (`rubric.txt`): "Could a home cook make this dish from what's written?" You are the
**expert chef**: you grade the same recipes by hand, and `score.py` tells you how often the judge agrees
with you. This folder is a testing tool only. It is not part of the website.

| File | What it is |
|---|---|
| `dataset.json` | 10 recipes: 3 from the seed data and 7 written with flaws on purpose (one is a perfect 5). |
| `rubric.txt` | The scorecard, 5 down to 1. |
| `prompts.py` | The judge's instructions. |
| `llm.py` | Sends the prompt to NVIDIA (or OpenAI, Anthropic, Mistral, or the mock). |
| `mock_judge.py` | A pretend judge for practice with no API key. It only ticks simple boxes. |
| `score.py` | Runs the judge on every recipe and compares it with your scores. |

You need Python 3.9 or newer. There is nothing to install.

## Steps

1. **Get the branch.**
   ```bash
   git fetch origin cursor/recipe-judge-evals-3f63
   git checkout cursor/recipe-judge-evals-3f63
   cd evals/recipe-judge
   ```
2. **Grade the recipes yourself first.** Open `dataset.json`. For each recipe, read it, decide a score
   using `rubric.txt`, and replace `"human_score": null` with your number, for example `"human_score": 3`.
   `known_issues` lists the problems I spotted. Fix or add to them if you see more. Grade **before**
   running the real judge, so its answers don't sway you. The judge never sees `known_issues` or your scores.
3. **Practice run (no key needed).**
   ```bash
   python3 score.py --provider mock
   ```
4. **Real judge.** Type your key in the terminal only. Never put it in a file or commit it.
   ```bash
   export NVIDIA_API_KEY=...
   python3 score.py --provider nvidia
   ```
   The model defaults to `nvidia/nemotron-3.5-lightning-30b-a3b`. To use a different one, set `NVIDIA_MODEL`.
   Add `--show-prompt` to see exactly what the judge reads.

## Reading the output

Each row shows the judge's score, your score, and the judge's reason. Under each row is your
`known_issues`, so you can check whether the judge found the **same** problem, not just the same number.
The last line, `Agreement with humans: exact X/10, within 1 point Y/10`, tells you how far to trust the
judge. Recipes you haven't graded yet are left out of that line, with a note.

Expect the mock to miss the clever flaws (the missing rice, the 10-minute turkey, the unlisted
parmesan). Catching those is the real judge's job.
