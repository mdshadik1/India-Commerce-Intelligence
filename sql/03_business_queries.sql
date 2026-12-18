-- ============================================================================
-- India Commerce Intelligence 360 - 27 Business Analysis SQL Queries (MySQL 8+)
-- Database: india_commerce_intelligence
-- ============================================================================

USE india_commerce_intelligence;

-- ----------------------------------------------------------------------------
-- SECTION A: SELECT, Filtering, Aggregations, GROUP BY & HAVING (Q1 - Q6)
-- ----------------------------------------------------------------------------

-- Q1: Executive Headline KPIs (Order-level & Item-level summary without double-counting)
-- Notice how CASE WHEN oi.order_item_id = 1 prevents summing order_value multiple times per order!
SELECT
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS total_item_rows,
    SUM(oi.quantity) AS total_units_sold,
    ROUND(SUM(CASE WHEN oi.order_item_id = 1 THEN o.order_value ELSE 0 END), 2) AS gross_order_value_inr,
    ROUND(
        SUM(CASE WHEN oi.order_item_id = 1 THEN o.order_value ELSE 0 END) / COUNT(DISTINCT o.order_id),
        2
    ) AS avg_order_value_inr,
    ROUND(SUM(oi.net_realized_item_value), 2) AS net_realized_revenue_inr,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS item_return_rate_pct
FROM order_items oi
INNER JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_datetime >= '2024-01-01';

-- Q2: Order Status Distribution & Revenue Share
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS order_share_pct,
    ROUND(SUM(order_value), 2) AS gross_order_value_inr,
    ROUND(AVG(order_value), 2) AS avg_order_value_inr
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- Q3: High-Value Orders Filter (Orders > INR 50,000 paid via EMI or Credit Card)
SELECT
    o.order_id,
    o.order_datetime,
    g.city,
    g.state,
    o.payment_method,
    o.items_count,
    o.order_value,
    o.amount_paid,
    o.order_status
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN geography g ON c.geography_id = g.geography_id
WHERE o.order_value > 50000
  AND o.payment_method IN ('EMI', 'Credit Card')
ORDER BY o.order_value DESC
LIMIT 25;

-- Q4: Categories with High Return Rates (HAVING return_rate_pct > 15%)
SELECT
    p.category,
    COUNT(*) AS total_items,
    SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) AS returned_items,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct,
    ROUND(SUM(oi.item_total), 2) AS gross_item_revenue_inr
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
HAVING ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) > 15.0
ORDER BY return_rate_pct DESC;

-- Q5: Top 10 Sub-Categories by Net Realized Revenue (minimum 500 items sold)
SELECT
    p.category,
    p.sub_category,
    COUNT(*) AS total_items,
    SUM(oi.quantity) AS total_units,
    ROUND(SUM(oi.item_total), 2) AS gross_item_revenue_inr,
    ROUND(SUM(oi.net_realized_item_value), 2) AS net_realized_revenue_inr,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category, p.sub_category
HAVING COUNT(*) >= 500
ORDER BY net_realized_revenue_inr DESC
LIMIT 10;

-- Q6: Cancellation Reasons & Lost Gross Order Value
SELECT
    cancel_reason,
    COUNT(*) AS cancelled_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_cancellations_pct,
    ROUND(SUM(order_value), 2) AS lost_gross_order_value_inr
FROM orders
WHERE order_status = 'Cancelled'
  AND cancel_reason IS NOT NULL
GROUP BY cancel_reason
ORDER BY cancelled_orders DESC;

-- ----------------------------------------------------------------------------
-- SECTION B: INNER JOIN, LEFT JOIN & CASE Statements (Q7 - Q13)
-- ----------------------------------------------------------------------------

-- Q7: State-wise Performance Scorecard (INNER JOIN orders -> customers -> geography)
SELECT
    g.state,
    g.region,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS active_customers,
    ROUND(SUM(o.order_value), 2) AS gross_order_value_inr,
    ROUND(AVG(o.order_value), 2) AS avg_order_value_inr,
    ROUND(100.0 * AVG(o.is_late_delivery), 2) AS late_delivery_rate_pct
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
INNER JOIN geography g ON c.geography_id = g.geography_id
GROUP BY g.state, g.region
ORDER BY gross_order_value_inr DESC;

-- Q8: City Tier Logistics & Delivery SLA Performance
SELECT
    g.city_tier,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(o.order_value), 2) AS gross_order_value_inr,
    ROUND(AVG(o.promised_delivery_days), 2) AS avg_promised_days,
    ROUND(AVG(o.actual_delivery_days), 2) AS avg_actual_days,
    ROUND(100.0 * AVG(o.is_late_delivery), 2) AS late_delivery_rate_pct
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
INNER JOIN geography g ON c.geography_id = g.geography_id
WHERE o.actual_delivery_days IS NOT NULL
GROUP BY g.city_tier
ORDER BY g.city_tier;

-- Q9: Return Impact Across All Products Including Zero-Return Products (LEFT JOIN returns)
SELECT
    p.category,
    COUNT(oi.order_item_id) AS total_items_ordered,
    COUNT(r.return_id) AS total_return_requests,
    SUM(CASE WHEN r.return_status = 'Approved' THEN 1 ELSE 0 END) AS approved_returns,
    SUM(CASE WHEN r.return_status = 'Rejected' THEN 1 ELSE 0 END) AS rejected_returns,
    ROUND(COALESCE(SUM(CASE WHEN r.return_status = 'Approved' THEN r.refund_amount ELSE 0 END), 0), 2) AS approved_refund_inr,
    ROUND(100.0 * COUNT(r.return_id) / COUNT(*), 2) AS return_rate_pct
FROM order_items oi
INNER JOIN products p ON oi.product_id = p.product_id
LEFT JOIN returns r ON oi.order_id = r.order_id AND oi.order_item_id = r.order_item_id
GROUP BY p.category
ORDER BY approved_refund_inr DESC;

-- Q10: Payment Method Risk Analysis (COD vs Digital Payments using CASE)
SELECT
    o.payment_method,
    CASE
        WHEN o.payment_method = 'Cash on Delivery' THEN 'Cash on Delivery (COD)'
        ELSE 'Prepaid / Digital'
    END AS payment_group,
    COUNT(*) AS total_orders,
    ROUND(SUM(o.order_value), 2) AS gross_order_value_inr,
    SUM(CASE WHEN o.order_status = 'RTO (Returned to Origin)' THEN 1 ELSE 0 END) AS rto_orders,
    ROUND(100.0 * SUM(CASE WHEN o.order_status = 'RTO (Returned to Origin)' THEN 1 ELSE 0 END) / COUNT(*), 2) AS rto_rate_pct,
    SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders
FROM orders o
GROUP BY o.payment_method, payment_group
ORDER BY total_orders DESC;

-- Q11: Discount Band Return Rate & Revenue Analysis (CASE categorization)
SELECT
    CASE
        WHEN oi.discount_pct = 0 THEN '0% (No Discount)'
        WHEN oi.discount_pct <= 20 THEN '1-20%'
        WHEN oi.discount_pct <= 40 THEN '21-40%'
        WHEN oi.discount_pct <= 60 THEN '41-60%'
        ELSE '60%+'
    END AS discount_tier,
    COUNT(*) AS total_items,
    ROUND(SUM(oi.item_total), 2) AS gross_item_revenue_inr,
    SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) AS returned_items,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM order_items oi
GROUP BY discount_tier
ORDER BY return_rate_pct ASC;

-- Q12: Fulfillment Channel Comparison (Marketplace Warehouse vs Seller)
SELECT
    p.fulfilled_by,
    COUNT(*) AS total_items,
    ROUND(SUM(oi.item_total), 2) AS gross_item_revenue_inr,
    ROUND(AVG(o.actual_delivery_days), 2) AS avg_delivery_days,
    ROUND(100.0 * AVG(o.is_late_delivery), 2) AS late_delivery_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM order_items oi
INNER JOIN orders o ON oi.order_id = o.order_id
INNER JOIN products p ON oi.product_id = p.product_id
GROUP BY p.fulfilled_by;

-- Q13: Plus Member vs Non-Plus Member Ordering Behavior
SELECT
    CASE WHEN c.is_plus_member = 1 THEN 'Plus Member' ELSE 'Regular Customer' END AS membership_tier,
    COUNT(DISTINCT c.customer_id) AS active_customers,
    COUNT(o.order_id) AS total_orders,
    ROUND(COUNT(o.order_id) * 1.0 / COUNT(DISTINCT c.customer_id), 2) AS orders_per_customer,
    ROUND(SUM(o.order_value), 2) AS gross_order_value_inr,
    ROUND(AVG(o.order_value), 2) AS avg_order_value_inr,
    ROUND(AVG(o.shipping_fee), 2) AS avg_shipping_fee_inr
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
GROUP BY membership_tier;

-- ----------------------------------------------------------------------------
-- SECTION C: Subqueries & Common Table Expressions (CTEs) (Q14 - Q20)
-- ----------------------------------------------------------------------------

-- Q14: Products Performing Above Their Own Category's Average Revenue (Correlated Subquery)
WITH product_rev AS (
    SELECT
        p.product_id,
        p.category,
        p.sub_category,
        p.brand,
        COUNT(*) AS items_sold,
        ROUND(SUM(oi.item_total), 2) AS product_revenue_inr
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.product_id, p.category, p.sub_category, p.brand
)
SELECT
    pr.product_id,
    pr.category,
    pr.sub_category,
    pr.brand,
    pr.items_sold,
    pr.product_revenue_inr
FROM product_rev pr
WHERE pr.product_revenue_inr > (
    SELECT AVG(pr2.product_revenue_inr)
    FROM product_rev pr2
    WHERE pr2.category = pr.category
)
ORDER BY pr.product_revenue_inr DESC
LIMIT 20;

-- Q15: High-Return Sellers Flagged Above Overall Platform Return Rate (Scalar Subquery)
SELECT
    s.seller_id,
    s.seller_rating,
    COUNT(*) AS total_items_sold,
    SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) AS returned_items,
    ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS seller_return_rate_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN sellers s ON p.seller_id = s.seller_id
GROUP BY s.seller_id, s.seller_rating
HAVING COUNT(*) >= 200
   AND (100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*)) > (
       SELECT 100.0 * SUM(CASE WHEN is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*)
       FROM order_items
   )
ORDER BY seller_return_rate_pct DESC
LIMIT 20;

-- Q16: Sale Event vs Non-Sale Day Performance Using CTE
WITH sale_orders AS (
    SELECT
        o.order_id,
        o.sale_event_clean,
        o.order_value,
        oi.discount_pct,
        oi.is_returned,
        oi.net_realized_item_value
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
)
SELECT
    sale_event_clean,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS total_items,
    ROUND(AVG(discount_pct), 2) AS avg_discount_pct,
    ROUND(SUM(net_realized_item_value), 2) AS net_realized_revenue_inr,
    ROUND(100.0 * SUM(CASE WHEN is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS item_return_rate_pct
FROM sale_orders
GROUP BY sale_event_clean
ORDER BY total_orders DESC;

-- Q17: Return Reason Deep-Dive with Refund Impact (CTE)
WITH return_summary AS (
    SELECT
        r.return_reason,
        COUNT(*) AS total_returns,
        SUM(CASE WHEN r.return_status = 'Approved' THEN 1 ELSE 0 END) AS approved_returns,
        ROUND(SUM(CASE WHEN r.return_status = 'Approved' THEN r.refund_amount ELSE 0 END), 2) AS total_refund_inr,
        ROUND(AVG(r.days_to_return), 2) AS avg_days_to_return,
        ROUND(AVG(r.refund_days), 2) AS avg_refund_processing_days
    FROM returns r
    GROUP BY r.return_reason
)
SELECT
    return_reason,
    total_returns,
    ROUND(100.0 * total_returns / SUM(total_returns) OVER (), 2) AS share_of_returns_pct,
    approved_returns,
    total_refund_inr,
    avg_days_to_return,
    avg_refund_processing_days
FROM return_summary
ORDER BY total_returns DESC;

-- Q18: Clean Multi-CTE Executive Order + Item Reconciliation Report
WITH order_kpis AS (
    SELECT
        COUNT(*) AS total_orders,
        ROUND(SUM(order_value), 2) AS gross_order_value_inr,
        ROUND(SUM(amount_paid), 2) AS total_amount_paid_inr,
        ROUND(AVG(order_value), 2) AS avg_order_value_inr
    FROM orders
),
item_kpis AS (
    SELECT
        COUNT(*) AS total_item_rows,
        SUM(quantity) AS total_units,
        ROUND(SUM(gross_delivered_value), 2) AS gross_delivered_item_value_inr,
        ROUND(SUM(net_realized_item_value), 2) AS net_realized_revenue_inr,
        SUM(CASE WHEN is_returned = 1 THEN 1 ELSE 0 END) AS returned_items
    FROM order_items
)
SELECT
    ok.total_orders,
    ik.total_item_rows,
    ik.total_units,
    ok.gross_order_value_inr,
    ok.total_amount_paid_inr,
    ok.avg_order_value_inr,
    ik.gross_delivered_item_value_inr,
    ik.net_realized_revenue_inr,
    ik.returned_items,
    ROUND(100.0 * ik.returned_items / ik.total_item_rows, 2) AS item_return_rate_pct
FROM order_kpis ok
CROSS JOIN item_kpis ik;

-- Q19: Customer Age Group & Device Channel Matrix (CTE)
WITH customer_orders AS (
    SELECT
        c.age_group,
        o.device,
        o.order_id,
        o.order_value
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
)
SELECT
    age_group,
    device,
    COUNT(*) AS orders,
    ROUND(SUM(order_value), 2) AS gross_order_value_inr,
    ROUND(AVG(order_value), 2) AS avg_order_value_inr
FROM customer_orders
GROUP BY age_group, device
ORDER BY age_group, orders DESC;

-- Q20: Courier Partner SLA Scorecard (CTE)
WITH delivered_orders AS (
    SELECT
        courier_partner,
        promised_delivery_days,
        actual_delivery_days,
        delivery_delay_days,
        is_late_delivery
    FROM orders
    WHERE delivered_datetime IS NOT NULL
)
SELECT
    courier_partner,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(promised_delivery_days), 2) AS avg_promised_days,
    ROUND(AVG(actual_delivery_days), 2) AS avg_actual_days,
    ROUND(100.0 * AVG(is_late_delivery), 2) AS late_delivery_rate_pct,
    SUM(CASE WHEN delivery_delay_days >= 2 THEN 1 ELSE 0 END) AS severely_late_2plus_days
FROM delivered_orders
GROUP BY courier_partner
ORDER BY late_delivery_rate_pct ASC;

-- ----------------------------------------------------------------------------
-- SECTION D: Window Functions - Ranking, Running Totals & MoM Trends (Q21 - Q27)
-- ----------------------------------------------------------------------------

-- Q21: Monthly Revenue, Running Total (Cumulative Revenue), and MoM Growth %
WITH monthly_rev AS (
    SELECT
        DATE_FORMAT(order_datetime, '%Y-%m') AS order_month,
        COUNT(*) AS total_orders,
        ROUND(SUM(order_value), 2) AS monthly_gross_revenue_inr
    FROM orders
    GROUP BY DATE_FORMAT(order_datetime, '%Y-%m')
)
SELECT
    order_month,
    total_orders,
    monthly_gross_revenue_inr,
    ROUND(SUM(monthly_gross_revenue_inr) OVER (ORDER BY order_month), 2) AS cumulative_revenue_inr,
    LAG(monthly_gross_revenue_inr) OVER (ORDER BY order_month) AS prev_month_revenue_inr,
    ROUND(
        100.0 * (monthly_gross_revenue_inr - LAG(monthly_gross_revenue_inr) OVER (ORDER BY order_month))
        / NULLIF(LAG(monthly_gross_revenue_inr) OVER (ORDER BY order_month), 0),
        2
    ) AS mom_growth_pct
FROM monthly_rev
ORDER BY order_month;

-- Q22: 3-Month Moving Average of Monthly Orders & Revenue
WITH monthly_stats AS (
    SELECT
        DATE_FORMAT(order_datetime, '%Y-%m') AS order_month,
        COUNT(*) AS total_orders,
        ROUND(SUM(order_value), 2) AS monthly_revenue_inr
    FROM orders
    GROUP BY DATE_FORMAT(order_datetime, '%Y-%m')
)
SELECT
    order_month,
    total_orders,
    monthly_revenue_inr,
    ROUND(AVG(monthly_revenue_inr) OVER (
        ORDER BY order_month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_3m_avg_revenue_inr
FROM monthly_stats
ORDER BY order_month;

-- Q23: Top 3 Best-Selling Products per Category (DENSE_RANK Window Function)
WITH product_sales AS (
    SELECT
        p.category,
        p.product_id,
        p.brand,
        p.sub_category,
        SUM(oi.quantity) AS units_sold,
        ROUND(SUM(oi.item_total), 2) AS gross_revenue_inr
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.category, p.product_id, p.brand, p.sub_category
),
ranked_products AS (
    SELECT
        *,
        DENSE_RANK() OVER (PARTITION BY category ORDER BY gross_revenue_inr DESC) AS category_rank
    FROM product_sales
)
SELECT
    category,
    category_rank,
    product_id,
    sub_category,
    brand,
    units_sold,
    gross_revenue_inr
FROM ranked_products
WHERE category_rank <= 3
ORDER BY category, category_rank;

-- Q24: Top 2 Cities per Region by Gross Order Value (ROW_NUMBER)
WITH city_rev AS (
    SELECT
        g.region,
        g.state,
        g.city,
        g.city_tier,
        COUNT(o.order_id) AS total_orders,
        ROUND(SUM(o.order_value), 2) AS gross_order_value_inr
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN geography g ON c.geography_id = g.geography_id
    GROUP BY g.region, g.state, g.city, g.city_tier
),
ranked_cities AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY region ORDER BY gross_order_value_inr DESC) AS region_city_rank
    FROM city_rev
)
SELECT
    region,
    region_city_rank,
    city,
    state,
    city_tier,
    total_orders,
    gross_order_value_inr
FROM ranked_cities
WHERE region_city_rank <= 2
ORDER BY region, region_city_rank;

-- Q25: Pareto / Cumulative Revenue Contribution Across Categories
WITH cat_rev AS (
    SELECT
        p.category,
        ROUND(SUM(oi.item_total), 2) AS gross_item_revenue_inr
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.category
)
SELECT
    category,
    gross_item_revenue_inr,
    ROUND(100.0 * gross_item_revenue_inr / SUM(gross_item_revenue_inr) OVER (), 2) AS revenue_share_pct,
    ROUND(
        100.0 * SUM(gross_item_revenue_inr) OVER (ORDER BY gross_item_revenue_inr DESC)
        / SUM(gross_item_revenue_inr) OVER (),
        2
    ) AS cumulative_revenue_share_pct
FROM cat_rev
ORDER BY gross_item_revenue_inr DESC;

-- Q26: Monthly Return Rate Trend & Category Share of Returns
WITH monthly_returns AS (
    SELECT
        DATE_FORMAT(o.order_datetime, '%Y-%m') AS order_month,
        COUNT(*) AS total_items,
        SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) AS returned_items,
        ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    GROUP BY DATE_FORMAT(o.order_datetime, '%Y-%m')
)
SELECT
    order_month,
    total_items,
    returned_items,
    return_rate_pct,
    ROUND(return_rate_pct - LAG(return_rate_pct) OVER (ORDER BY order_month), 2) AS mom_return_rate_pp_change
FROM monthly_returns
ORDER BY order_month;

-- Q27: Repeat Order Cadence & Customer Spend Rank (Top 20 Customers by Gross Order Value)
WITH cust_spend AS (
    SELECT
        c.customer_id,
        g.city,
        g.state,
        c.is_plus_member,
        COUNT(o.order_id) AS total_orders,
        ROUND(SUM(o.order_value), 2) AS total_gross_spend_inr,
        ROUND(AVG(o.order_value), 2) AS avg_order_value_inr,
        MIN(o.order_datetime) AS first_order_dt,
        MAX(o.order_datetime) AS last_order_dt
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN geography g ON c.geography_id = g.geography_id
    GROUP BY c.customer_id, g.city, g.state, c.is_plus_member
)
SELECT
    RANK() OVER (ORDER BY total_gross_spend_inr DESC) AS spend_rank,
    customer_id,
    city,
    state,
    is_plus_member,
    total_orders,
    total_gross_spend_inr,
    avg_order_value_inr,
    first_order_dt,
    last_order_dt
FROM cust_spend
ORDER BY spend_rank
LIMIT 20;
