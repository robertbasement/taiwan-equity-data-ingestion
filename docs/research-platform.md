# Quantitative Research Platform

> **Status:** lightweight capability overview. File-level claims and the public component link await a dedicated review of the Streamlit repository.

## Known role

```mermaid
flowchart LR
    Marts["Research-ready marts"]
    App["Streamlit research platform"]
    Methods["Factor diagnostics<br/>portfolio tests<br/>regressions<br/>backtests"]
    Findings["Research findings"]
    Blog["Bilingual research blog"]

    Marts --> App --> Methods --> Findings --> Blog
```

Prior platform inspection supports the high-level presence of factor diagnostics, portfolio-sorting workflows, regression analysis, statistical inference, and backtesting. This page deliberately avoids presenting a module-by-module method inventory until the research repository has been reviewed specifically for public documentation.

## Research boundary

The application is downstream of the dbt research marts. That keeps ingestion details out of research code and makes data timing, transformations, and factor definitions reviewable before portfolio results are interpreted.

The public research story will emphasize:

- the economic question and source variables;
- point-in-time information availability;
- portfolio formation without look-ahead bias;
- diagnostics and statistical inference;
- robustness and limitations; and
- a reproducible path from mart inputs to published findings.

## Pending detailed review

Before expanding this page, verify and document:

- the exact mart interface and runtime data-access path;
- implemented research methods and their owning modules;
- portfolio weighting, rebalancing, and transaction-cost assumptions;
- regression estimators and covariance choices;
- exportable research artifacts; and
- deployment, test, and reproducibility boundaries.

The first featured case study and public blog links remain placeholders until that review is complete.

