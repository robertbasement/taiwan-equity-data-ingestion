# Taiwan Equity Data Ingestion

A sanitized public representation of the ingestion layer in a larger Taiwan Equity Research Platform.

This repository demonstrates ingestion architecture, event coordination, raw-data contracts, and retry/idempotency decisions through documentation and a synthetic local example. The production ingestion implementation remains private; downstream analytics and research components will be linked here as their public repositories are finalized.

## What problem does this platform solve?

Taiwan market, revenue, financial-statement, and corporate-action data arrive through different formats and disclosure cycles. The platform separates acquisition from transformation and research so that incomplete source runs are stopped early, heterogeneous fields become stable analytical inputs, and research applications consume governed marts rather than scraper output.

## End-to-end architecture

```mermaid
flowchart LR
    Sources["Taiwan market and<br/>disclosure data"]
    Ingestion["PRIVATE ingestion layer<br/>scrape, stage, normalize, validate"]
    Raw["BigQuery raw contract<br/>six canonical tables"]
    Dbt["Analytics engineering<br/>dbt + BigQuery"]
    Marts["Point-in-time<br/>research marts"]
    Research["Quantitative research<br/>Streamlit"]
    Publication["Research findings<br/>bilingual blog"]

    Sources --> Ingestion --> Raw --> Dbt --> Marts --> Research --> Publication
```

This is an application and data-flow diagram, not a claim that all cloud infrastructure is reproducible from this public repository. Scheduler, event-routing, IAM, and runtime deployment configuration remain outside this portfolio surface.

## Platform layers

| Layer | Responsibility | Public detail |
| --- | --- | --- |
| [Data ingestion](docs/ingestion.md) | Collect, stage, normalize, validate, and publish canonical raw tables | Architecture and engineering decisions only; implementation is private |
| [Analytics engineering](docs/analytics-engineering.md) | Transform raw data into point-in-time research marts with dbt and BigQuery | Boundary summary here; detailed V1 documentation is maintained in the separately reviewed analytics repository |
| [Quantitative research](docs/research-platform.md) | Run factor diagnostics, portfolio tests, regressions, and backtests in Streamlit | High-level capability map pending a dedicated repository review |
| Research publication | Turn validated findings into an interviewable, bilingual research narrative | Public blog link pending |

## Featured research case study

> **Coming next:** a documented Taiwan equity factor study showing the path from source availability and point-in-time features to portfolio construction, statistical inference, and interpretable research output.

The case study will be added only after its data lineage, assumptions, and results are ready for public review.

## Component map

| Component | Visibility | Status |
| --- | --- | --- |
| This sanitized ingestion repository | Public portfolio | Ready for human publication review |
| Production ingestion repository | Private | Complete implementation retained privately |
| dbt analytics repository | Link pending | V1 documentation reviewed; public repository link pending |
| Streamlit research repository | Link pending | Public README and repository review pending |
| Bilingual research blog | Link pending | Featured case-study publication pending |

## Engineering principles

- Preserve raw source responses before applying analytical interpretation.
- Do not publish a multi-source batch until required inputs pass completeness gates.
- Normalize source-specific schemas at a controlled ingestion boundary.
- Make retried period loads converge on the same canonical state.
- Treat raw table names as an explicit contract with downstream dbt models.
- Keep point-in-time modeling and research logic downstream of ingestion.
- Distinguish runtime data validation from automated software testing.
- Document what is implemented separately from externally configured infrastructure.

## Current scope and limitations

This repository intentionally contains no production scrapers, cloud endpoints, credentials, deployment defaults, operational notebooks, or datasets. It includes one [fully local ingestion-pattern demo](examples/ingestion_demo.py), but that example is educational and is not production code.

The private ingestion implementation has known engineering debt, including inconsistent atomicity across period-replacement workflows, mutable raw snapshots, limited automated test coverage, and deployment configuration that is not represented as Infrastructure as Code. See [the ingestion boundary](docs/ingestion.md) and [architecture notes](docs/architecture.md) for the factual scope.

## Links

- dbt analytics repository — pending public review
- Streamlit research repository — pending public review
- bilingual research blog — pending first featured case study
