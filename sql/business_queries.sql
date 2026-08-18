-- BigQuery business-question queries used against the Yelp business table
-- loaded by dags/gcs_to_bigquery_dag.py.
--
-- Replace `your_dataset.your_table` with your actual BigQuery dataset and
-- table name (this placeholder is intentional -- see data/README.md and
-- the main README's Installation section).

-- ---------------------------------------------------------------------
-- Business Question 1:
-- What combination of attributes (service options, business hours,
-- parking availability) and business characteristics (location, category)
-- are most common among the top-rated businesses in major categories?
-- ---------------------------------------------------------------------
WITH HighPerformanceBusinesses AS (
  SELECT
    categories,
    attributes,
    city,
    AVG(stars) AS average_rating,
    AVG(review_count) AS average_review_count
  FROM
    `your_dataset.your_table`
  WHERE
    stars >= 4.0 AND review_count > 50
  GROUP BY
    categories, attributes, city
)
SELECT
  categories,
  attributes,
  city,
  average_rating,
  average_review_count
FROM
  HighPerformanceBusinesses
ORDER BY
  average_rating DESC, average_review_count DESC
LIMIT 100;

-- ---------------------------------------------------------------------
-- Business Question 2:
-- In different cities, which business categories are oversaturated (many
-- businesses with low average ratings and reviews), and which show
-- potential opportunities (fewer businesses with high average ratings)?
-- ---------------------------------------------------------------------
WITH CategoryAnalysis AS (
  SELECT
    city,
    categories,
    COUNT(*) AS business_count,
    AVG(stars) AS average_rating,
    AVG(review_count) AS average_review_count
  FROM
    `your_dataset.your_table`
  GROUP BY
    city, categories
)
SELECT
  city,
  categories,
  business_count,
  average_rating,
  average_review_count,
  CASE
    WHEN business_count > 50 AND average_rating < 3.5 THEN 'Saturated'
    WHEN business_count < 20 AND average_rating > 4.0 THEN 'Opportunity'
    ELSE 'Neutral'
  END AS market_condition
FROM
  CategoryAnalysis
ORDER BY
  city, market_condition, average_rating DESC;
