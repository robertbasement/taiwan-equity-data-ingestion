-- Substitute the dataset identifier before running in BigQuery.
WITH market_days AS (
  SELECT DISTINCT date
  FROM `{dataset}.int_daily_prices_adjusted`
  WHERE raw_close > 0 AND date <= @as_of
), sessions AS (
  SELECT date, LAG(date) OVER (ORDER BY date) AS signal_date FROM market_days
), benchmark_days AS (
  SELECT date
  FROM `{dataset}.int_daily_prices_adjusted`
  WHERE ticker = '0050' AND raw_close > 0 AND date <= @as_of
), formations AS (
  SELECT date AS entry_date, signal_date
  FROM sessions JOIN benchmark_days USING (date)
  WHERE EXTRACT(DAY FROM date) >= 15
  QUALIFY ROW_NUMBER() OVER (PARTITION BY DATE_TRUNC(date, MONTH) ORDER BY date) = 1
), periods AS (
  SELECT *, LEAD(entry_date) OVER (ORDER BY entry_date) AS exit_date
  FROM formations
), signals AS (
  SELECT p.*, d.ticker, d.market_cap, d.yoy_growth,
    d.revenue_month, d.revenue_aligned_date, d.revenue_prior_year
  FROM periods p
  JOIN `{dataset}.mart_factor_research_daily` d ON d.date = p.signal_date
  WHERE d.ticker != '0050'
  UNION ALL
  SELECT p.*, '0050', NULL, NULL, NULL, NULL, NULL FROM periods p
)
SELECT s.*,
  IF(e.raw_close > 0, e.adj_close, NULL) AS entry_price,
  IF(x.raw_close > 0, x.adj_close, NULL) AS exit_price
FROM signals s
LEFT JOIN `{dataset}.int_daily_prices_adjusted` e ON e.ticker = s.ticker AND e.date = s.entry_date
LEFT JOIN `{dataset}.int_daily_prices_adjusted` x ON x.ticker = s.ticker AND x.date = s.exit_date
WHERE s.entry_date >= '2014-01-01' AND s.exit_date IS NOT NULL
ORDER BY entry_date, ticker
