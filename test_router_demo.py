from router_demo import mask, pick_tier, ask

def test_masks_email_phone_ssn():
    out = mask("jane@x.com, 202-555-0147, 123-45-6789")
    assert out == "[EMAIL], [PHONE], [SSN]"

def test_simple_prompt_goes_light():
    assert pick_tier("What's the capital of Japan?") == "light"

def test_hard_prompt_goes_heavy():
    assert pick_tier("Debug this stack trace for me") == "heavy"

def test_no_pii_reaches_model():
    r = ask("Reach me at a@b.com")
    assert "a@b.com" not in r["sent"]
