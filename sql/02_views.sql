-- ============================================================================
-- India Commerce Intelligence 360 - Analytical SQL Views
-- ============================================================================

USE india_commerce_intelligence;

-- 1. Order-level enriched view (safe for order counts, AOV, and regional totals)
CREATE OR REPLACE VIEW vw_orders_enriched AS
SELECT
    o.order_id,
    o.order_datetime,
    DATE(o.order_datetime) AS order_date,
    DATE_FORMAT(o.order_datetime, '%Y-%m') AS order_year_month,
    YEAR(o.order_datetime) AS order_year,
    MONTH(o.order_datetime) AS order_month,
    o.customer_id,
    c.gender,
    c.age,
    c.age_group,
    c.is_plus_member,
    g.city,
    g.state,
    g.region,
    g.city_tier,
    o.sale_event_clean,
    o.device,
    o.payment_method,
    o.coupon_used,
    o.coupon_discount,
    o.shipping_fee,
    o.cod_fee,
    o.items_count,
    o.order_value,
    o.amount_paid,
    o.courier_partner,
    o.promised_delivery_days,
    o.actual_delivery_days,
    o.delivery_delay_days,
    o.is_late_delivery,
    o.order_status,
    o.cancel_reason
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN geography g ON c.geography_id = g.geography_id;

-- 2. Full item-level analytical view (safe for category, product, and return analysis)
CREATE OR REPLACE VIEW vw_order_items_enriched AS
SELECT
    oi.order_id,
    oi.order_item_id,
    o.order_datetime,
    DATE_FORMAT(o.order_datetime, '%Y-%m') AS order_year_month,
    o.customer_id,
    c.is_plus_member,
    g.city,
    g.state,
    g.region,
    g.city_tier,
    o.payment_method,
    o.sale_event_clean,
    o.order_status,
    oi.product_id,
    p.category,
    p.sub_category,
    p.brand,
    p.is_size_based,
    p.mrp,
    p.seller_id,
    s.seller_rating,
    p.fulfilled_by,
    oi.quantity,
    oi.discount_pct,
    oi.discount_band,
    oi.selling_price,
    oi.item_total,
    oi.item_discount_amount,
    oi.item_status,
    oi.is_returned,
    oi.review_rating,
    oi.gross_delivered_value,
    oi.net_realized_item_value,
    r.return_id,
    r.return_requested_date,
    r.days_to_return,
    r.return_reason,
    r.return_status,
    r.refund_mode,
    r.refund_amount,
    r.refund_days
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN geography g ON c.geography_id = g.geography_id
JOIN products p ON oi.product_id = p.product_id
JOIN sellers s ON p.seller_id = s.seller_id
LEFT JOIN returns r ON oi.order_id = r.order_id AND oi.order_item_id = r.order_item_id;

-- 3. Monthly KPI Summary View
CREATE OR REPLACE VIEW vw_monthly_kpis AS
SELECT
    DATE_FORMAT(o.order_datetime, '%Y-%m') AS order_year_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS total_items,
    SUM(oi.quantity) AS total_units_sold,
    ROUND(SUM(oi.item_total), 2) AS gross_item_revenue,
    ROUND(SUM(oi.net_realized_item_value), 2) AS net_realized_revenue,
    SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) AS returned_items,
    ROUND(
        100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS item_return_rate_pct
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_datetime, '%Y-%m')
ORDER BY order_year_month;

-- 4. Category Scorecard View
CREATE OR REPLACE VIEW vw_category_scorecard AS
SELECT
    p.category,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(*) AS total_items,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.item_total), 2) AS gross_item_revenue,
    ROUND(SUM(oi.net_realized_item_value), 2) AS net_realized_revenue,
    ROUND(AVG(oi.discount_pct), 2) AS avg_discount_pct,
    SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) AS returned_items,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY gross_item_revenue DESC;
