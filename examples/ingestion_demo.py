"""Local demonstration of a multi-source ingestion pattern.

The payloads are synthetic. This module makes no network or cloud calls and does
not import or reproduce the private production ingestion implementation.
"""

from __future__ import annotations

import json
from typing import Any


EXPECTED_MARKETS = {"listed", "otc"}


class IncompleteRunError(ValueError):
    """Raised when a canonical batch does not contain every required market."""


def parse_number(value: str) -> float:
    """Normalize a formatted numeric string from either synthetic source."""
    return float(value.replace(",", "").strip())


def normalize_listed(payload: dict[str, Any], trading_date: str) -> list[dict[str, Any]]:
    """Map a row-oriented synthetic listed-market payload to canonical fields."""
    fields = payload["fields"]
    positions = {name: index for index, name in enumerate(fields)}

    return [
        {
            "date": trading_date,
            "ticker": row[positions["security_code"]],
            "open": parse_number(row[positions["open_price"]]),
            "close": parse_number(row[positions["close_price"]]),
            "volume": int(parse_number(row[positions["shares_traded"]])),
            "market": "listed",
        }
        for row in payload["rows"]
    ]


def normalize_otc(payload: dict[str, Any], trading_date: str) -> list[dict[str, Any]]:
    """Map a record-oriented synthetic OTC payload to the same canonical fields."""
    return [
        {
            "date": trading_date,
            "ticker": quote["symbol"],
            "open": parse_number(quote["day_open"]),
            "close": parse_number(quote["day_close"]),
            "volume": int(parse_number(quote["trade_volume"])),
            "market": "otc",
        }
        for quote in payload["quotes"]
    ]


def require_complete_markets(rows: list[dict[str, Any]]) -> None:
    """Stop publication when one required market is absent or empty."""
    present = {row["market"] for row in rows}
    missing = EXPECTED_MARKETS - present
    if missing:
        raise IncompleteRunError(f"missing required markets: {sorted(missing)}")


def replace_date(
    existing: list[dict[str, Any]],
    incoming: list[dict[str, Any]],
    trading_date: str,
) -> list[dict[str, Any]]:
    """Return a convergent date replacement, analogous to a retry-safe load."""
    retained = [row for row in existing if row["date"] != trading_date]
    by_key = {
        (row["date"], row["ticker"]): row
        for row in retained + incoming
    }
    return sorted(by_key.values(), key=lambda row: (row["date"], row["ticker"]))


def build_demo_batch(trading_date: str) -> list[dict[str, Any]]:
    """Normalize two intentionally different mock schemas and apply the gate."""
    listed_payload = {
        "fields": [
            "security_code",
            "open_price",
            "close_price",
            "shares_traded",
        ],
        "rows": [["0001", "100.0", "101.5", "12,000"]],
    }
    otc_payload = {
        "quotes": [
            {
                "symbol": "0002",
                "day_open": "50.0",
                "day_close": "49.5",
                "trade_volume": "8,500",
            }
        ]
    }

    rows = normalize_listed(listed_payload, trading_date)
    rows.extend(normalize_otc(otc_payload, trading_date))
    require_complete_markets(rows)
    return rows


def main() -> None:
    trading_date = "2099-01-02"
    canonical_batch = build_demo_batch(trading_date)

    first_load = replace_date([], canonical_batch, trading_date)
    retried_load = replace_date(first_load, canonical_batch, trading_date)
    assert retried_load == first_load

    print(json.dumps(retried_load, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

