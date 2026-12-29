USE petrovision_ai;

-- 1. Latest available observations
SELECT * FROM oil_prices ORDER BY date DESC LIMIT 10;

-- 2. Brent and WTI average prices by year
SELECT YEAR(date) AS year,
       AVG(brent_usd_per_barrel) AS avg_brent,
       AVG(wti_usd_per_barrel) AS avg_wti
FROM oil_prices
GROUP BY YEAR(date)
ORDER BY year;

-- 3. Largest absolute daily Brent returns
SELECT date, brent_usd_per_barrel, brent_return_1d
FROM oil_market_features
WHERE brent_return_1d IS NOT NULL
ORDER BY ABS(brent_return_1d) DESC
LIMIT 20;

-- 4. Statistically detected Brent shock dates
SELECT date, brent_usd_per_barrel, brent_return_1d, brent_shock_threshold
FROM oil_market_features
WHERE brent_price_shock = 1
ORDER BY date DESC;

-- 5. Average Brent-WTI spread by year
SELECT YEAR(date) AS year, AVG(brent_minus_wti_usd) AS avg_spread
FROM oil_prices
GROUP BY YEAR(date)
ORDER BY year;

-- 6. Number of available price observations by year
SELECT YEAR(date) AS year, COUNT(*) AS observation_rows,
       SUM(brent_usd_per_barrel IS NOT NULL) AS brent_observations,
       SUM(wti_usd_per_barrel IS NOT NULL) AS wti_observations
FROM oil_prices
GROUP BY YEAR(date)
ORDER BY year;
