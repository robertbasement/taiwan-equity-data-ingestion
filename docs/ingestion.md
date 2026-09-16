# Private Data Ingestion Layer

> **Visibility boundary:** the production implementation is private. This document exposes engineering decisions and data contracts, not scraper recipes, operational identifiers, or deployment configuration.

## Problem statement

The ingestion layer converts heterogeneous Taiwan equity source responses into a stable raw-data boundary for analytics. Its core responsibility is to prevent source-specific formats, incomplete cross-market runs, and replayed events from leaking directly into research models.

The implemented domains are daily prices, monthly revenue, quarterly income statements and balance sheets, and market-specific dividend events.

## Processing pattern

```mermaid
flowchart LR
    SourceA["Source format A"]
    SourceB["Source format B"]
    Scrape["Private collectors"]
    Raw["Raw object staging"]
    Gate{"Complete and<br/>period-consistent?"}
    Normalize["Canonical fields"]
    Replace["Period replacement"]
    Contract["BigQuery raw contract"]

    SourceA --> Scrape
    SourceB --> Scrape
    Scrape --> Raw --> Gate
    Gate -->|yes| Normalize --> Replace --> Contract
    Gate -->|no| Stop["Stop without downstream publication"]
```

Raw storage and processing are intentionally separate. This preserves source responses for diagnosis while allowing processors to evolve canonical field mappings without mixing collection and analytical interpretation.

## Heterogeneous-source normalization

The private processors handle several kinds of source variation:

- separate listed and over-the-counter market layouts;
- alternate field labels across market APIs;
- multi-level HTML headings for monthly disclosures;
- ROC and Gregorian year representations;
- numeric strings containing separators or null-like values; and
- statement data divided by market, statement type, and industry variant.

Normalization produces stable keys, periods, and numeric fields before loading. Exact endpoint paths, request headers, and production payloads are intentionally omitted because they are operational details rather than the portfolio’s main engineering story.

## Completion gates

Implemented gates include:

- daily prices publish a raw-ready event only after both required markets have been staged;
- quarterly collection requires all configured source variants to respond and applies minimum target-period coverage thresholds;
- quarterly income and balance coverage must remain within an acceptable ratio;
- quarterly processing repeats combined-market ticker-count, pair-coverage, period, and duplicate checks; and
- monthly processing refuses to replace a period when normalization produces no usable records.

These checks reduce the risk of treating a partial disclosure cycle as a valid full-market snapshot.

## Events, retries, and idempotency

Raw-ready events carry the staged object locations, target period, and—except for the dividend workflow—a run identifier. Processors raise failures rather than silently acknowledging them, allowing the surrounding event runtime to retry where configured.

Successful repeated loads converge by replacing a target period:

| Domain | Replacement behavior | Atomicity |
| --- | --- | --- |
| Daily prices | Delete and append one trading date | Retry-aware but not atomic |
| Monthly revenue | Run-specific staging followed by transactional delete and insert | Atomic within the BigQuery transaction |
| Quarterly statements | Validate the pair, then separately delete and append each table’s quarter | Pair publication is gated, but the two table writes are not atomic |
| Dividends | Overwrite the current-year partition for each market independently | Market-specific; no cross-market transaction |

This is an idempotency strategy for period refreshes, not a claim of exactly-once event delivery.

## BigQuery raw-data contract

| Table | Intended grain | Downstream purpose |
| --- | --- | --- |
| `daily_prices_partitioned` | Trading date × ticker | Price, return, liquidity, and universe inputs |
| `monthly_revenue` | Month × ticker | Revenue and growth characteristics |
| `income_statement` | Quarter × ticker | Earnings, profitability, and operating inputs |
| `balance_sheet` | Quarter × ticker | Size, book value, leverage, and balance-sheet inputs |
| `sii_dividend` | Listed-market source event rows by date and ticker | Corporate-action adjustment input |
| `otc_dividend` | OTC source event rows by date and ticker | Corporate-action adjustment input |

The six table names are confirmed by both the private processors and the downstream dbt source declaration. Dividend uniqueness is not explicitly enforced by the private loader, so its grain is descriptive rather than a uniqueness guarantee.

## Known limitations

- Daily-price range and duplicate validation exists but is disabled before the production load.
- Daily-price and quarterly delete/append sequences are not transactional.
- The two quarterly tables can be temporarily inconsistent if the second load fails.
- Canonical raw objects are overwritten rather than stored as immutable run snapshots.
- Dividend markets refresh independently and do not share a completion gate or run identifier.
- Automated software tests are limited and currently do not form a working regression suite.
- Complete scheduler, event-routing, IAM, retry, dead-letter, and monitoring configuration is not represented in the private repository.

The local [sanitized ingestion demo](../examples/ingestion_demo.py) illustrates normalization, cross-market gating, and convergent period replacement without depending on the private implementation.

