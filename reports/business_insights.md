# Business Insights & Recommendations — India Commerce Intelligence 360

> **Scope & Authenticity Disclosure:** All metrics below are computed directly from the cleaned 100,000-item (`54,519` complete orders) working dataset extracted from the synthetic Kaggle marketplace dataset (`2024-01-01` to `2026-09-30`). Profit/margin figures are intentionally excluded because cost of goods sold (COGS) is not present in the dataset.

---

### Insight 1: Extreme Revenue Concentration in Mobiles & Electronics (76% of Gross Item Revenue)
- **Supporting Metric:** `Mobiles` (`₹15.28 Cr`, `44.99%`) and `Electronics` (`₹10.53 Cr`, `31.01%`) together generate **`₹25.80 Cr` (`76.00%`)** of total gross item revenue (`₹33.95 Cr`), despite accounting for only **`11.83%`** (`11,826` of `100,000`) of item lines.
- **What It Means:** High-ticket categories (`Electronics` avg selling price `₹32,426`, `Mobiles` `₹13,999`) drive top-line GMV, while high-volume categories like `Fashion - Women` (`13,925` items) contribute only `2.68%` of gross revenue.
- **Business Importance:** Marketplace GMV is heavily sensitive to supply availability, EMI/credit affordability, and fulfillment reliability in just two categories.
- **Actionable Recommendation:** Protect high-value `Mobiles` and `Electronics` orders with dedicated pre-dispatch quality checks, insured courier SLAs, and targeted EMI/bank offers during peak quarters.

---

### Insight 2: Apparel & Footwear Drive 63.1% of All Returns While Representing Only 8.9% of Revenue
- **Supporting Metric:** `Fashion - Women` (`25.26%` return rate, `3,518` returns), `Fashion - Men` (`22.53%`, `2,548` returns), and `Footwear` (`21.70%`, `1,842` returns) account for **`7,908` of `12,536` total returns (`63.08%`)**, despite generating only `6.86%` of gross revenue (`₹2.33 Cr`). By contrast, `Grocery` has `0.00%` returns and `Books` has `2.37%`.
- **What It Means:** Reverse logistics volume is overwhelmingly concentrated in size- and fit-sensitive fashion categories.
- **Business Importance:** Every apparel return incurs two-way shipping and inspection friction on low-ticket items (`₹503`–`₹731` avg selling price), disproportionately eroding unit economics.
- **Actionable Recommendation:** Roll out standardized brand-level size charts, customer fit-feedback ("Runs Small / True to Size / Runs Large") badges, and exchange-first workflows instead of immediate cash refunds in Fashion & Footwear.

---

### Insight 3: Deep Discounting Strongly Correlates with Exponential Return Rates (41.3% at 60%+ Off)
- **Supporting Metric:** Item return rate climbs monotonically across every discount tier:
  - `0% (No Discount)`: **`2.99%`** (`61` / `2,041` items)
  - `1–20%`: **`5.88%`** (`1,378` / `23,440` items)
  - `21–40%`: **`10.73%`** (`4,990` / `46,484` items)
  - `41–60%`: **`19.91%`** (`5,093` / `25,578` items)
  - `60%+`: **`41.27%`** (`1,014` / `2,457` items)
- **What It Means:** Steeply discounted items (`60%+` off) are returned nearly **14× more frequently** than full-price items and **7× more** than 1–20% discounted items.
- **Business Importance:** Impulse purchases triggered by extreme markdowns inflate gross sales temporarily but lead to heavy post-sale reverse-logistics overhead and `₹2.58 Cr` in approved refunds.
- **Actionable Recommendation:** Audit `60%+` clearance SKUs for quality/listing mismatches and test partial "final-sale / exchange-only" rules on ultra-deep clearance fashion items.

---

### Insight 4: Sizing & Quality Mismatches Account for Over 51% of All Customer Returns
- **Supporting Metric:** Among `12,536` returned items, the top reasons are `Quality not as expected` (**`19.36%`**, `2,427` returns, `₹53.72 lakh` refunded), `Size too small` (**`15.56%`**, `1,951` returns), and `Size too large` (**`10.62%`**, `1,331` returns). Combined sizing issues (`26.18%`) + quality/image mismatch (`19.36%` + `6.38%`) explain **`51.92%`** of all returns.
- **What It Means:** More than half of all returns stem from pre-purchase expectation gaps rather than shipping damage (`8.94%`) or wrong-item errors (`6.33%`).
- **Business Importance:** Pre-purchase catalog clarity is a much larger lever for return reduction than warehouse packing changes alone.
- **Actionable Recommendation:** Enforce high-resolution product images, mandatory material/GSM descriptions, and automated size recommendation prompts on `is_size_based = True` listings.

---

### Insight 5: Cash on Delivery (COD) Accounts for 100% of RTO Losses and Elevated Return Rates
- **Supporting Metric:** Out of `54,519` orders, `UPI` leads volume (`26,993` orders, `49.51%`, `0.00%` RTO), while `Cash on Delivery` (`13,089` orders, `24.01%`) accounts for **`100%` (`593` of `593`) of all RTO (Returned to Origin) orders** (`4.53%` COD RTO rate, `₹42.25 lakh` in lost gross order value) and a **`15.05%` item return rate** (vs `11.79%` for UPI).
- **What It Means:** COD carries zero upfront buyer commitment, resulting in doorstep refusals (`RTO`) and higher post-delivery remorse.
- **Business Importance:** RTO orders incur outbound and return courier costs with zero realized revenue.
- **Actionable Recommendation:** Introduce OTP/WhatsApp confirmation for high-value COD orders, offer instant `₹25–₹50` or `2%` UPI conversion nudges at checkout, and disable COD for repeat high-RTO accounts.

---

### Insight 6: Festive Sale Events Boost AOV (Especially Diwali) but Trigger 46% Higher Return Rates
- **Supporting Metric:** Sale-event orders exhibit **`15.71%`–`17.19%` return rates** (e.g., `Republic Day Sale` `17.19%`, `Diwali Sale` `16.77%`, `Festive Mega Sale` `16.71%`) with `~40%` average discounts, compared to **`11.41%`** on `Regular / Non-Sale Day` (`28.13%` avg discount). However, `Diwali Sale` delivers the highest AOV (**`₹6,883.02`** vs `₹6,197.11` regular).
- **What It Means:** Seasonal sales successfully expand basket size and order volume, but heavier discounting and festive urgency create a predictable post-sale return wave.
- **Business Importance:** Operations and refund cash-flow teams must plan reverse-logistics capacity right after festive peaks.
- **Actionable Recommendation:** Pre-stage reverse-pickup capacity in top metro hubs during October–November and extend festive return-window triage (automated store-credit incentives for fast re-orders).

---

### Insight 7: October Is the Consistent Annual Revenue Peak (With Synchronized Return Spikes)
- **Supporting Metric:** October recorded the highest monthly gross order value in both full calendar years: **`₹1.81 Cr`** (`2,629` orders, `15.85%` return rate) in `2024-10`, and **`₹1.77 Cr`** (`2,826` orders, `15.04%` return rate) in `2025-10` — roughly **2.5×–3×** typical off-peak months like `2024-05` (`₹54.10 lakh`, `968` orders).
- **What It Means:** Demand follows a sharp Q4 festive surge every October, followed by secondary lifts in December and January.
- **Business Importance:** Static year-round staffing and inventory targets either under-serve October demand or over-staff Q2 troughs.
- **Actionable Recommendation:** Align inventory replenishment, seller stock commitments, and temporary courier capacity 6 weeks ahead of October, while tightening SLA monitoring during peak weeks.

---

### Insight 8: South & West Regions Generate 60.3% of Gross Order Value, Led by Maharashtra & Karnataka
- **Supporting Metric:** `South` (`18,769` orders, `₹12.01 Cr`, AOV `₹6,397.46`) and `West` (`13,715` orders, `₹8.47 Cr`, AOV `₹6,179.06`) together contribute **`₹20.48 Cr` (`60.33%`)** of total gross order value. At the state level, **Maharashtra** leads (`10,056` orders, `₹6.22 Cr`), followed by **Karnataka** (`6,053` orders, `₹3.96 Cr`), **Tamil Nadu** (`5,711` orders, `₹3.67 Cr`), and **Delhi** (`5,201` orders, `₹3.25 Cr`).
- **What It Means:** Marketplace demand is anchored in major southern and western urban corridors, though Tier 2 hubs like Jaipur (`1,784` orders), Lucknow (`1,765`), and Coimbatore (`1,417`) show healthy AOVs (`₹6,006`–`₹6,067`).
- **Business Importance:** Regional warehouse placement directly governs delivery speed and shipping cost efficiency.
- **Actionable Recommendation:** Prioritize forward-stocking fast-moving `Mobiles` and `Electronics Accessories` in West/South regional fulfillment centers while scaling Tier 2 hub coverage.

---

### Insight 9: Tier 3 Cities Suffer a 35.6% Late Delivery Rate — Over 1.5× Worse Than Tier 1 & Tier 2
- **Supporting Metric:** Delivery SLA degrades sharply in `Tier 3` cities (`8,067` orders): average delivery takes **`5.29 days`** with a **`35.56%` late delivery rate**, versus **`1.99 days`** (`23.40%` late) in `Tier 1` and **`3.05 days`** (`20.91%` late) in `Tier 2`. State hotspots include **Uttarakhand** (`35.49%` late, `16.08%` return rate) and **Jharkhand** (`35.44%` late, `15.49%` return rate).
- **What It Means:** Note that `Uttarakhand` and `Jharkhand` have BOTH the highest late delivery rates (`~35.5%`) AND the highest state-level return rates (`15.5%–16.1%`, compared to the `12.54%` average), aligning with `Arrived late` accounting for `9.78%` (`1,226` items) of all returns!
- **Business Importance:** Unrealistic delivery promises in Tier 3 regions directly trigger customer dissatisfaction and avoidable returns/cancellations (`Delivery time too long` caused `467` cancelled orders worth `₹25.61 lakh`).
- **Actionable Recommendation:** Calibrate promised delivery windows (`promised_delivery_days`) upward by 1–2 days for Tier 3 pin codes and partner with regional last-mile couriers in Uttarakhand and Jharkhand.

---

### Insight 10: Marketplace Warehouse Fulfillment Outperforms Seller Fulfillment on Both Speed & Returns
- **Supporting Metric:** Items fulfilled by `Marketplace Warehouse` (`43,241` items) achieved a **`22.83%` late delivery rate** and **`11.75%` return rate**, compared to **`26.97%` late delivery rate** and **`13.13%` return rate** for `Seller`-fulfilled items (`56,759` items).
- **What It Means:** Centralizing fulfillment improves SLA adherence by **`4.14 percentage points`** and reduces item returns by **`1.38 percentage points`**.
- **Business Importance:** Moving high-return or high-delay sellers onto Marketplace Warehouse fulfillment reduces both late-delivery churn and reverse-logistics losses.
- **Actionable Recommendation:** Incentivize top `Seller`-fulfilled merchants with high late/return rates to onboard high-velocity SKUs into Marketplace Warehouse storage.

---

### Insight 11: Buyer Remorse & Price Shopping Drive 50.8% of Pre-Shipment Cancellations
- **Supporting Metric:** Out of `2,310` cancelled orders (`₹1.48 Cr` lost gross order value), `Changed my mind` (`593` orders, `₹41.32 lakh`) and `Found cheaper elsewhere` (`580` orders, `₹39.21 lakh`) represent **`50.78%`** of cancellations, followed by `Delivery time too long` (`467` orders, `₹25.61 lakh`), `Ordered by mistake` (`429`), and `Payment issue` (`241`).
- **What It Means:** Half of pre-dispatch cancellations reflect price comparison or hesitation immediately after checkout, while `20.2%` stem from slow promised delivery dates.
- **Business Importance:** `₹1.48 Cr` in gross demand is lost before items even leave the warehouse.
- **Actionable Recommendation:** Add instant checkout payment retry flows (`Payment issue`), dynamic delivery-date clarity before order placement, and price-match or loyalty cashback reminders for Plus/repeat shoppers.

---

### Insight 12: High-Value Electronics Products Show Wide Quality/Return Dispersion (e.g., Televisions at 10.6% vs Laptops at 4.5%)
- **Supporting Metric:** Inside `Electronics`, `Laptops` (`₹4.25 Cr`, `933` items) maintain a low **`4.50%` return rate**, whereas `Televisions` (`₹2.59 Cr`, `771` items) suffer a **`10.64%` return rate** (more than double `Laptops`). Individual high-ticket TV SKUs such as `P01073` (avg rating `3.6`) reach a `13.58%` return rate.
- **What It Means:** Big-screen / fragile electronics face higher transit damage and defect dissatisfaction, leading to outsized single-item refund exposure (`Electronics` approved refunds total `₹70.50 lakh` across just `200` returned items — averaging **`₹35,252` per approved TV/Electronics refund**!).
- **Business Importance:** Even a small percentage reduction in `Televisions` returns saves tens of lakhs in high-value reverse logistics and open-box depreciation.
- **Actionable Recommendation:** Mandate open-box delivery verification with technician installation for `Televisions` and flag products with `product_avg_rating < 3.8` for supplier QA review.
