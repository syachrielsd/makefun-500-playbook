"""The 72-Hour Zero-Capital $500 Playbook.

Writes one tight step-by-step playbook to entry.txt.
Stdlib only. Deterministic: the same bytes on every run.

Invariants the program enforces before writing: the playbook is 1-1000
characters, its five step prices are $100 each (parsed from the step lines
and summed, not just counted), the text states "Total $500", and the file
is verified byte-identical on read-back after the write.
"""

import os
import re
from pathlib import Path

PLAYBOOK = (
    "Hour 0-4: build one demo with your AI assistant: a checkout page that "
    "loads in 1.9s. Send 20 pitches.\n"
    "1. Upwork: Shopify owners, slow mobile checkout. Fix it in 24h, $100. "
    "'I fix slow Shopify checkouts in 24h for $100. Demo loads in 1.9s, want the link?'\n"
    "2. Fiverr: Etsy sellers, abandoned carts. 3 cart-recovery emails in 24h, $100. "
    "'3 cart emails in 24h for $100. First email free.'\n"
    "3. Reddit r/forhire: SaaS founders, dead onboarding. 5 onboarding emails in 48h, $100. "
    "'I write 5 onboarding emails in 48h for $100. Reply and I send a sample.'\n"
    "4. X DMs: newsletter writers, no welcome email. 3-email welcome series in 24h, $100. "
    "'I write your welcome series in 24h for $100. Sample from your last issue, want it?'\n"
    "5. Contra: local gyms, no booking page. Landing page plus booking form in 48h, $100. "
    "'Booking page in 48h for $100, paid on first booking.'\n"
    "Day 2: deliver 1-2, collect $200. Day 3: deliver 3-5, collect $300. Total $500. "
    "Paid on delivery by Upwork escrow, Fiverr, Stripe."
)

STEP_PRICE_RE = re.compile(r"^([1-5])\. .*?, \$(\d+)\.", re.MULTILINE)


def step_prices(text: str) -> list[int]:
    """Price of each numbered step, parsed from its own sentence."""
    prices = {}
    for match in STEP_PRICE_RE.finditer(text):
        prices[int(match.group(1))] = int(match.group(2))
    if sorted(prices) != [1, 2, 3, 4, 5]:
        raise ValueError(f"expected steps 1-5 with prices, got {sorted(prices)}")
    return [prices[i] for i in range(1, 6)]


def validate(text: str) -> None:
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"playbook is {len(text)} chars, gate needs 1-1000")
    if text.endswith("\n"):
        raise ValueError("playbook must not end with a trailing newline")
    if text.count("$100") != 10:  # 5 step prices + 5 script prices
        raise ValueError("playbook must price five $100 steps")
    prices = step_prices(text)
    if sum(prices) != 500:
        raise ValueError(f"step prices sum to ${sum(prices)}, need $500")
    if "Total $500" not in text:
        raise ValueError('playbook must state "Total $500"')
    # Day-split arithmetic must match the step prices too.
    if "$200" not in text or "$300" not in text:
        raise ValueError("playbook must show the $200/$300 day split")


def output_dir() -> Path:
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    return Path("/output")


def main() -> None:
    validate(PLAYBOOK)
    outdir = output_dir()
    outdir.mkdir(parents=True, exist_ok=True)
    target = outdir / "entry.txt"
    target.write_text(PLAYBOOK, encoding="utf-8")
    # Read-back: the written bytes must be exactly the validated text.
    if target.read_bytes() != PLAYBOOK.encode("utf-8"):
        raise ValueError("entry.txt read-back differs from the playbook")


if __name__ == "__main__":
    main()
