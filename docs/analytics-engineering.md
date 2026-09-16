# Analytics Engineering

> **Status:** lightweight platform-boundary document. Detailed V1 models and temporal semantics are documented in the separately reviewed analytics repository; its public link is pending.

## Known role

```mermaid
flowchart LR
    Raw["BigQuery raw data<br/>six ingestion tables"]
    Dbt["dbt transformations"]
    Marts["Point-in-time<br/>research marts"]

    Raw --> Dbt --> Marts
```

The confirmed upstream contract is the set of six raw tables documented in [the ingestion layer](ingestion.md). The analytics layer declares those exact tables as dbt sources and is responsible for converting ingestion-oriented records into research-ready BigQuery datasets.

The intended engineering boundary is important: scrapers preserve and normalize source data, while dbt owns analytical definitions, temporal alignment, model lineage, and research-mart construction.

## Documentation boundary

To keep this ingestion and platform overview focused, this document intentionally does not duplicate the analytics repository's specific:

- dbt model names or layer counts;
- materializations, incremental strategies, or partition configuration;
- tests, freshness checks, or source constraints;
- factor definitions or point-in-time lag rules;
- orchestration and deployment behavior; or
- exact mart schemas consumed by the research application.

Those details belong with the dbt project so its code, tests, and documentation can be reviewed together rather than copied into this overview.
