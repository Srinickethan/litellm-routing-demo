# litellm-routing-demo

Cost-aware LLM routing with PII masking, built on [LiteLLM](https://github.com/BerriAI/litellm)'s Router.

- **PII masking:** emails, phone numbers and SSNs are replaced before any text reaches a model.
- **Routing:** simple prompts go to a light model (Claude Haiku), complex ones to a stronger model (Claude Sonnet).
- **Fallbacks:** if one model fails, LiteLLM retries on the other.
- **Tests:** pytest checks the masking and routing rules.

## Run

```bash
pip install litellm pytest
python router_demo.py          # offline, uses LiteLLM mock responses
pytest -q                      # 4 tests
export ANTHROPIC_API_KEY=...   # optional
python router_demo.py --live   # real model calls
```

Example output:

```
[light] sent: Email me at [EMAIL] or call [PHONE] with my order status.
[heavy] sent: Analyze why our checkout latency doubled after the last deploy and compare two fixes.
2/3 requests routed to the light model
```
