"""One function, ask(prompt, provider) -> text. Talks to NVIDIA, OpenAI, Anthropic, Mistral, or the offline mock.
Uses only the Python standard library, so there is nothing to pip install."""
import json
import os
import urllib.error
import urllib.request

from mock_judge import mock_reply


def pick_provider(name=None):
    """Explicit choice > LLM_PROVIDER env var > whichever API key is set > mock."""
    name = name or os.getenv("LLM_PROVIDER")
    if name:
        return name
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("MISTRAL_API_KEY"):
        return "mistral"
    if os.getenv("NVIDIA_API_KEY"):
        return "nvidia"
    return "mock"


def ask(prompt, provider):
    if provider == "mock":
        return mock_reply(prompt)
    if provider == "openai":
        data = _post("https://api.openai.com/v1/chat/completions",
                     {"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                     {"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"), "temperature": 0,
                      "messages": [{"role": "user", "content": prompt}]})
        return data["choices"][0]["message"]["content"]
    if provider == "anthropic":
        data = _post("https://api.anthropic.com/v1/messages",
                     {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                     {"model": os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest"), "max_tokens": 400,
                      "temperature": 0, "messages": [{"role": "user", "content": prompt}]})
        return data["content"][0]["text"]
    if provider == "mistral":
        data = _post("https://api.mistral.ai/v1/chat/completions",
                     {"Authorization": f"Bearer {os.environ['MISTRAL_API_KEY']}"},
                     {"model": os.getenv("MISTRAL_MODEL", "mistral-small-latest"), "temperature": 0,
                      "messages": [{"role": "user", "content": prompt}]})
        return data["choices"][0]["message"]["content"]
    if provider == "nvidia":
        data = _post("https://integrate.api.nvidia.com/v1/chat/completions",
                     {"Authorization": f"Bearer {os.environ['NVIDIA_API_KEY']}"},
                     {"model": os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"), "temperature": 0,
                      "max_tokens": 4000, "messages": [{"role": "user", "content": prompt}]})
        msg = data["choices"][0]["message"]
        return msg.get("content") or msg.get("reasoning_content") or ""
    raise ValueError(f"Unknown provider {provider!r}: use mock, openai, anthropic, mistral, or nvidia")


def _post(url, headers, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=float(os.getenv("LLM_TIMEOUT", "60"))) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"The AI service said no (HTTP {e.code}): {e.read().decode(errors='replace')}")
    except (urllib.error.URLError, TimeoutError) as e:
        raise SystemExit(f"No reply from the AI service in time ({e}).")
