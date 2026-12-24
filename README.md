# Marketing Budget Scenario Model

A Python model that simulates how revenue changes across different marketing budget allocations — using the same diminishing returns formula applied in Google Ads forecasting.

---

## The Business Problem

Marketing teams need to answer three questions before committing to an annual plan:
- What revenue should we expect at our current budget?
- What happens if budget gets cut or increased?
- Are we allocating our existing budget in the smartest way?

This model answers all three — and shows that reoptimising the same budget often generates more revenue than simply spending more.

---

## Formula

Uses a **logarithmic response curve** for diminishing returns:

```
Revenue = Base ROAS × Saturation × ln(1 + Spend / Saturation)
```

Each extra dollar returns less than the one before. All channel parameters are illustrative assumptions.

---

## The 4 Scenarios

| Scenario | Budget | Logic |
|---|---|---|
| Current | $600K | Baseline — existing allocation |
| Conservative | $480K | 20% cut applied proportionally |
| Aggressive | $780K | 30% increase applied proportionally |
| Optimised | $600K | Same budget, reallocated to maximise marginal ROAS |

The **Optimised scenario** uses a greedy marginal ROAS algorithm — iteratively allocating $5K increments to whichever channel has the highest incremental return at its current spend level. This gives a near-optimal split (in $5K steps, with a $10K floor per channel).

---

## Key Findings

1. **Reoptimising the same $600K budget generates about $564K in additional revenue** with zero incremental spend — purely by moving money from saturated channels to under-invested ones
2. **A 30% budget increase produces a blended ROAS of 4.96x** — lower than the current 5.17x but still efficient, confirming room to scale
3. **Google Shopping and Performance Max have the highest marginal ROAS** and should receive budget first in any incremental scenario
4. **Meta and Display saturate fastest** — beyond current spend levels, incremental returns fall sharply

---

## Charts

### 1. Scenario Comparison
Spend, projected revenue, and blended ROAS across all 4 scenarios.

![Budget scenario comparison](outputs/01_scenario_comparison.png)

---

### 2. Diminishing Returns Curves
Revenue response curves for each channel. Dots mark current spend level — channels where the dot sits on the flat part of the curve are oversaturated.

![Diminishing returns by channel](outputs/02_diminishing_returns.png)

---

### 3. Recommended Budget Reallocation
How the Optimised scenario moves budget versus Current. Green = increase, red = decrease.

![Budget reallocation waterfall](outputs/03_budget_reallocation.png)

---

## How to Run

```bash
pip install pandas numpy matplotlib seaborn
python budget_model.py
```

Charts save to `/outputs/`. No external dataset needed — channel parameters are defined directly in the script.

---

## Channel Configuration

| Channel | Base ROAS | Saturation Point | Current Spend |
|---|---|---|---|
| Google Shopping | 8.5x | $500K | $180K |
| Google Search | 6.2x | $300K | $120K |
| Performance Max | 7.1x | $400K | $90K |
| Meta (Social) | 3.8x | $250K | $150K |
| Display / Retargeting | 2.9x | $150K | $60K |

Base ROAS and saturation values are illustrative assumptions, not measured benchmarks.

---

## Tools Used
Python · NumPy · pandas · Matplotlib · Seaborn