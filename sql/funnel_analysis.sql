-- ============================================================
-- E-Commerce Clickstream Funnel Analysis (DuckDB SQL)
-- ============================================================

-- 1. Overall Funnel Conversion & Step-to-Step Drop-off
WITH stage_counts AS (
    SELECT
        COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN session_id END) AS page_views,
        COUNT(DISTINCT CASE WHEN event_type = 'product_view' THEN session_id END) AS product_views,
        COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN session_id END) AS add_to_carts,
        COUNT(DISTINCT CASE WHEN event_type = 'begin_checkout' THEN session_id END) AS begin_checkouts,
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases
    FROM events
)
SELECT
    page_views,
    product_views,
    ROUND(product_views * 100.0 / page_views, 2) AS view_rate_pct,
    add_to_carts,
    ROUND(add_to_carts * 100.0 / product_views, 2) AS cart_rate_pct,
    begin_checkouts,
    ROUND(begin_checkouts * 100.0 / add_to_carts, 2) AS checkout_rate_pct,
    purchases,
    ROUND(purchases * 100.0 / begin_checkouts, 2) AS purchase_from_checkout_pct,
    ROUND(purchases * 100.0 / page_views, 2) AS overall_conversion_pct
FROM stage_counts;


-- 2. Segmented Funnel by Device (Mobile vs. Desktop)
SELECT
    device,
    COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN session_id END) AS sessions,
    COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN session_id END) AS add_to_carts,
    COUNT(DISTINCT CASE WHEN event_type = 'begin_checkout' THEN session_id END) AS checkouts,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases,
    ROUND(
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) * 100.0 /
        COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN session_id END),
        2
    ) AS conversion_rate_pct
FROM events
GROUP BY device
ORDER BY conversion_rate_pct DESC;


-- 3. Segmented Funnel by Traffic Source
SELECT
    traffic_source,
    COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN session_id END) AS sessions,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases,
    ROUND(
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) * 100.0 /
        COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN session_id END),
        2
    ) AS conversion_rate_pct
FROM events
GROUP BY traffic_source
ORDER BY conversion_rate_pct DESC;


-- 4. Cart Abandonment & Lost Revenue
WITH session_flags AS (
    SELECT
        session_id,
        MAX(price) AS cart_value,
        MAX(CASE WHEN event_type = 'add_to_cart' THEN 1 ELSE 0 END) AS added_to_cart,
        MAX(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchased
    FROM events
    GROUP BY session_id
)
SELECT
    COUNT(*) AS total_carts,
    SUM(CASE WHEN purchased = 0 THEN 1 ELSE 0 END) AS abandoned_carts,
    ROUND(SUM(CASE WHEN purchased = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS abandonment_rate_pct,
    ROUND(SUM(CASE WHEN purchased = 0 THEN cart_value ELSE 0 END), 2) AS lost_revenue_usd,
    ROUND(SUM(CASE WHEN purchased = 1 THEN cart_value ELSE 0 END), 2) AS realized_revenue_usd
FROM session_flags
WHERE added_to_cart = 1;