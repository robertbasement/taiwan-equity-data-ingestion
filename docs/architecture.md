# Platform Architecture

## Scope

This document describes the conceptual application and data flow of the Taiwan Equity Research Platform. It deliberately does not reproduce the private ingestion source code or claim a complete deployed cloud topology.

```mermaid
flowchart TB
    subgraph Sources[External data]
        Market["Market prices"]
        Disclosures["Revenue and financial disclosures"]
        Actions["Corporate actions"]
    end

    subgraph Private[Private ingestion implementation]
        Collect["Source-specific collection"]
        Stage["Raw object staging"]
        Gate["Completeness and period gates"]
        Normalize["Canonical normalization"]
        Load["Retry-aware period loading"]
        Collect --> Stage --> Gate --> Normalize --> Load
    end

    subgraph Warehouse[BigQuery]
        Raw["Raw contract<br/>six canonical tables"]
        Marts["Point-in-time<br/>research marts"]
    end

    Transform["dbt transformations"]
    App["Streamlit research platform"]
    Output["Research findings and bilingual blog"]

    Market --> Collect
    Disclosures --> Collect
    Actions --> Collect
    Load --> Raw --> Transform --> Marts --> App --> Output
```

## Evidence levels

| Connection | Status | Evidence boundary |
| --- | --- | --- |
| External Taiwan data → private ingestion | Implemented | Private scraper entry points exist for price, revenue, financial-statement, and dividend domains |
| Scrapers → raw object staging → processors | Implemented in code | GCS paths and raw-ready/GCS event handlers separate acquisition from processing |
| Processors → six BigQuery raw tables | Implemented | Destination table names and load behavior are present in processor code |
| Six raw tables → dbt sources | Confirmed contract | The analytics repository declares the same six raw table names as sources |
| dbt → point-in-time research marts | Platform boundary | Detailed model inventory is maintained in the separately reviewed analytics repository; public link pending |
| Research marts → Streamlit | Platform boundary | Detailed public interface inventory awaits the research-repository review |
| Streamlit → research publication | Portfolio workflow | Publication process and first public case study are pending |

“Implemented in code” does not prove that every event subscription or service is currently deployed. The private repository does not contain complete definitions for scheduling, Pub/Sub subscriptions, object-event routing, IAM, runtime services/jobs, monitoring, or alerting.

## Stable interface: ingestion to analytics

The strongest cross-repository boundary is the BigQuery raw-data contract:

- `daily_prices_partitioned`
- `monthly_revenue`
- `income_statement`
- `balance_sheet`
- `sii_dividend`
- `otc_dividend`

The production processors write these tables and the dbt project declares them as sources. Column-level schema governance and BigQuery DDL are not reproduced in this public repository.

## Architectural rationale

The layer boundaries isolate different kinds of change:

- upstream response changes are handled by source adapters and normalization;
- delayed or incomplete disclosures are handled before canonical publication;
- repeated events are handled through period replacement rather than blind accumulation;
- analytical definitions live in dbt rather than scrapers; and
- research methods operate on marts rather than operational payloads.

This separation makes the platform easier to explain, test, and evolve without presenting private operational implementation as public sample code.
