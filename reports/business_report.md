# Business Report: E-commerce Performance Review (Jan 2024 – Dec 2025)

**Prepared for:** Head of E-commerce / Marketing Director
**Prepared by:** Data & Business Analytics
**Data:** 6,000 customers · 10,024 orders · 17,675 line items · 145 products (synthetic, see README)

---

## 1. Executive summary

The business **grew net revenue 71% year over year** ($483k → $828k) at a healthy 30% gross margin, and almost half of buying customers come back for a second order. Growth, however, is hiding three profit leaks that can be fixed without extra marketing spend:

1. **Deep discounts destroy margin.** Orders discounted 21–30% earn a **3.7%** gross margin (vs 33.7% at full price) and are returned more often. November's record revenue produced *less* gross profit than October.
2. **Marketing dollars are not equally productive.** Email and Referral return **13x** and **about 6x** their acquisition cost in gross profit; Social Media returns only **1.7x** while receiving the largest budget.
3. **A quarter of revenue is quietly leaving.** 705 previously high-value customers (25% of revenue) have not purchased in over a year.

| KPI (Jan 2024 – Dec 2025) | Value |
|---|---|
| Net revenue | **$1.31M** |
| Gross profit / margin | **$398k / 30.4%** |
| Average order value (completed) | **$159.76** |
| Return rate (non-cancelled orders) | **15.7%** |
| Cancellation rate | 2.8% |
| Buying customers | 4,739 |
| Repeat-customer rate (≥2 completed orders) | **49.3%** |

> **Metric definitions.** *Net revenue* = line value after discount on **completed** orders only (returned orders are refunded, cancelled never ship; shipping fees excluded). *Gross profit* = net revenue − COGS.

---

## 2. Growth and seasonality

![Monthly trend](figures/01_monthly_trend.png)

- Monthly revenue grew roughly 10x from the first month ($11k) to the last ($110k), with a strong **Q4 peak** (Dec 2025: **$110k**, the best month on record).
- Average monthly revenue in Dec is roughly **3x January** — staffing, inventory and ad budgets should be planned around this curve.
- Jan 2025 shows +348% YoY only because Jan 2024 was the launch month; use Feb-onwards YoY (+31% to +53% in Q4 2025) as the better growth signal.
- **Watch November:** revenue was $94.5k but gross profit was only $18.4k (19.4% margin) versus 33.0% in October and 32.3% in December. Black Friday is buying revenue, not profit (see §5).

---

## 3. Category performance

![Category](figures/02_category_margin_returns.png)

| Category | Revenue share | Gross margin | Returned value |
|---|---|---|---|
| Electronics | **51.6%** | **18.7%** | 19.3% |
| Sports & Outdoors | 14.9% | 34.2% | 17.1% |
| Home & Kitchen | 14.1% | 40.8% | 15.5% |
| Apparel | 12.3% | 50.4% | **28.8%** |
| Beauty | 5.2% | **60.2%** | 14.2% |
| Books & Media | 1.8% | 29.0% | 13.3% |

- **Electronics is half the revenue but the thinnest margin.** Any price war or discount in this category hits profit hardest.
- **Apparel has attractive margins but ~29% of its value is returned**, which erodes the margin through reverse logistics. Size guides, fit feedback and better product imagery are the usual levers.
- **Beauty is under-scaled**: highest margin, low return rate, only 5% of revenue. It is the best candidate for cross-sell.

---

## 4. Customer acquisition: where does the next marketing dollar go?

![Channels](figures/03_channel_efficiency.png)

| Channel | Buying customers | CAC | Gross profit / customer | GP ÷ CAC | Repeat rate |
|---|---|---|---|---|---|
| Email | 498 | $7.54 | $99.53 | **13.2x** | **62.4%** |
| Referral | 505 | $16.14 | $93.18 | 5.8x | 56.8% |
| Paid Search | 1,018 | $31.67 | $78.21 | 2.5x | 45.8% |
| Social Media | 810 | **$41.77** | $71.96 | **1.7x** | **38.4%** |
| Organic Search | 1,250 | – | $82.54 | – | 47.5% |
| Direct | 536 | – | $94.07 | – | 57.1% |

- Social Media customers cost the most, spend the least and churn the fastest. The repeat-rate gap between Email and Social (62.4% vs 38.4%) is **statistically significant** (χ² test, p < 0.001).
- Payback is shortest for Email and Referral. Even a modest referral incentive is cheap relative to the profit those customers generate.
- *Caveat:* customers acquired late in 2025 have had less time to buy, so profit per customer is understated for all channels, but the **ranking** is stable.

---

## 5. Discounting: revenue vs. profit

![Discount](figures/07_discount_impact.png)

| Discount band | Net revenue | Gross margin | Returned value |
|---|---|---|---|
| 0% | $793k | 33.7% | 17.4% |
| 1–10% | $357k | 29.1% | 21.4% |
| 11–20% | $131k | 19.8% | 24.2% |
| 21–30% | $31k | **3.7%** | **25.7%** |

- The 21–30% band generated only ≈ **$1.1k of gross profit on $31k revenue**. It is effectively a giveaway.
- Discounted orders are returned **18.3%** of the time vs **13.6%** for full-price orders (χ² = 39, p < 0.001).
- *Caution:* this is an association. Discounts are concentrated in November and in certain categories, so part of the return gap may be driven by mix and seasonality. An A/B test of a 20% discount cap would give the causal answer.

---

## 6. Retention and customer value

![Cohort](figures/04_cohort_retention.png)

- On average **~16%** of a cohort buys again in month 1 after their first order; this decays to mostly **2–8%** per month from month 6 onward. There is no sign that newer cohorts retain worse (e.g. the Mar and Jul 2025 cohorts are among the strongest in month 1).
- Month 1–3 is the critical window: a post-purchase email flow in this window is the highest-leverage retention intervention.

![RFM](figures/05_rfm_segments.png)

| Segment | % customers | % revenue | Avg recency (days) | Avg orders |
|---|---|---|---|---|
| Loyal | 21.4% | 28.2% | 153 | 2.0 |
| Champions | 16.1% | **26.9%** | 61 | 2.6 |
| **At Risk (high value)** | 14.9% | **25.0%** | **429** | 2.6 |
| Needs Attention | 14.2% | 9.9% | 340 | 1.2 |
| Lost / Hibernating | 17.5% | 5.3% | 471 | 1.0 |
| New / Promising | 15.8% | 4.7% | 56 | 1.0 |

- **Champions + Loyal = 38% of customers and 55% of revenue.**
- The *At Risk (high value)* group bought 2.6 times on average but has been silent for over a year. Winning back is far cheaper than acquiring (CAC for Paid Search is $31.67).

---

## 7. Product concentration

![Pareto](figures/06_pareto_products.png)

- **58 of 145 products (40%) generate 80% of revenue**; 42 products together contribute only the last 5%.
- Long-tail SKUs are candidates for range review (inventory holding costs, catalogue clutter) — but check margin before cutting: some tail items (e.g. Beauty) are high margin.

---

## 8. Recommendations

| # | Action | Evidence | Expected impact | Effort |
|---|---|---|---|---|
| 1 | **Cap promotional discounts at 20%**, especially in Electronics; test with an A/B split during next Black Friday | 21–30% band: 3.7% margin, ~$1.1k profit on $31k revenue | Protects margin in the peak month (Nov margin 19% vs ~32% in adjacent months) | Low |
| 2 | **Shift budget from Social Media to Email & Referral**; launch a referral incentive | GP ÷ CAC: Email 13.2x, Referral 5.8x, Social 1.7x | More profit per marketing dollar; higher repeat rate | Medium |
| 3 | **Win-back campaign for 705 "At Risk" customers** | They produced 25% of revenue; each reactivation order ≈ $160 revenue / ≈ $49 gross profit | Reactivating 10% (~70 customers) ≈ $11k revenue per order placed | Low |
| 4 | **Post-purchase flow in months 1–3** (replenishment, cross-sell Beauty) | ~16% month-1 retention, decays quickly after | Lifts repeat rate (currently 49.3%) | Medium |
| 5 | **Reduce Apparel returns** (size guides, reviews) | 28.8% of Apparel value returned | Recovers margin on a 50%-margin category | Medium |
| 6 | **Range review of the 42 lowest-revenue SKUs** | Last 5% of revenue | Lower inventory cost | Low |

---

## 9. Methodology, limitations and next steps

- **Data is synthetic.** It was generated with realistic patterns and deliberate quality issues (see `src/generate_data.py` and `reports/data_quality_log.csv`). Findings illustrate the *method*, not a real company.
- **Return status is recorded at order level.** If one item in a multi-item order is returned, the whole order is flagged *Returned*; category-level return rates are therefore slightly inflated for categories that are often bought alongside others (e.g. Electronics). Item-level return data would fix this.
- **Customer value is truncated** by the 24-month window; later cohorts are under-measured.
- **Next steps:** (1) causal test of discount caps, (2) forecast Q1 2026 revenue with a seasonal model, (3) predict churn with a propensity model using RFM features, (4) build the Power BI dashboard from `powerbi_exports/` (see `docs/powerbi_dashboard_guide.md`).
