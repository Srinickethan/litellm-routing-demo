"""
Cost-aware LLM routing with PII masking, built on LiteLLM.

- Masks emails, phone numbers and SSNs before any text reaches a model.
- Sends simple prompts to a light model and complex ones to a stronger model.
- Falls back to the other model if the first call fails.

Runs offline by default (LiteLLM mock responses, no API key needed).
Add --live to call real models (set ANTHROPIC_API_KEY first).
"""
import re
import sys
from litellm import Router

LIVE = "--live" in sys.argv
LIGHT = "anthropic/claude-haiku-4-5"
HEAVY = "anthropic/claude-sonnet-4-5"

# ---- PII masking ---------------------------------------------------------
PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[EMAIL]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN]"),
    (re.compile(r"(\+?\d{1,2}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}\b"), "[PHONE]"),
]

def mask(text: str) -> str:
    for pattern, tag in PII:
        text = pattern.sub(tag, text)
    return text

# ---- routing rule --------------------------------------------------------
HARD_WORDS = ("analyze", "compare", "explain why", "debug", "design", "step by step")

def pick_tier(prompt: str) -> str:
    hard = len(prompt.split()) > 60 or any(w in prompt.lower() for w in HARD_WORDS)
    return "heavy" if hard else "light"

router = Router(
    model_list=[
        {"model_name": "light", "litellm_params": {"model": LIGHT}},
        {"model_name": "heavy", "litellm_params": {"model": HEAVY}},
    ],
    fallbacks=[{"light": ["heavy"]}, {"heavy": ["light"]}],
    num_retries=1,
)

def ask(prompt: str) -> dict:
    safe = mask(prompt)
    tier = pick_tier(safe)
    extra = {} if LIVE else {"mock_response": f"(mock answer from the {tier} model)"}
    resp = router.completion(model=tier, messages=[{"role": "user", "content": safe}], **extra)
    return {"tier": tier, "sent": safe, "answer": resp.choices[0].message.content}

if __name__ == "__main__":
    prompts = [
        "What's the capital of Japan?",
        "Email me at jane.doe@example.com or call 202-555-0147 with my order status.",
        "Analyze why our checkout latency doubled after the last deploy and compare two fixes.",
    ]
    light = 0
    for p in prompts:
        r = ask(p)
        light += r["tier"] == "light"
        print(f"[{r['tier']:5}] sent: {r['sent']}\n        got:  {r['answer']}\n")
    print(f"{light}/{len(prompts)} requests routed to the light model")
