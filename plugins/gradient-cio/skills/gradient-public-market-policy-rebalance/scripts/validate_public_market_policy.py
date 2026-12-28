#!/usr/bin/env python3
"""Validate a Public Market Portfolio policy and rebalance report."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))

from public_market_report_validator import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main(sys.argv, "policy"))
