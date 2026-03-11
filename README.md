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

Uses a **square root diminishing returns model** — a common assumption in media mix modelling:

```
New ROAS = Base ROAS × (Base Spend / New Spend) ^ 0.5
New Revenue = New ROAS × New Spend
```

As spend doubles, ROAS falls by ~29% (1/√2 ≈ 0.71) — reflecting how each incremental dollar reaches a progressively less engaged audience. This is a widely used assumption in media mix modelling — ROAS declines as spend increases, but not linearly.

---

## The 4 Scenarios

| Scenario | Budget | Logic |
|---|---|---|
| Current | $600K | Baseline — existing allocation |
| Conservative | $480K | 20% cut applied proportionally |
| Aggressive | $780K | 30% increase applied proportionally |
| Optimised | $600K | Same budget, reallocated to maximise marginal ROAS |

The **Optimised scenario** uses a greedy marginal ROAS algorithm — iteratively allocating $5K increments to whichever channel has the highest incremental return at its current spend level. This finds the mathematically optimal split of the same $600K.

---

## Key Findings

1. **Reoptimising the same $600K budget generates $300K in additional revenue** with zero incremental spend — purely by moving money from saturated channels to under-invested ones
2. **A 30% budget increase produces a blended ROAS of 5.1x** — lower than the current 5.85x but still efficient, confirming room to scale
3. **Google Shopping and Performance Max have the highest marginal ROAS** and should receive budget first in any incremental scenario
4. **Meta and Display saturate fastest** — beyond current spend levels, incremental returns fall sharply

---

## Charts

### 1. Scenario Comparison
Spend, projected revenue, and blended ROAS across all 4 scenarios.

![Budget scenario comparison](images/scenario_comparison.png)

---

### 2. Diminishing Returns Curves
Revenue response curves for each channel. Dots mark current spend level — channels where the dot sits on the flat part of the curve are oversaturated.

![Diminishing returns by channel](images/diminishing_returns.png)

---

### 3. Recommended Budget Reallocation
How the Optimised scenario moves budget versus Current. Green = increase, red = decrease.

![Budget reallocation waterfall](images/budget_reallocation.png)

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

Base ROAS values reflect real-world e-commerce benchmarks. Saturation points reflect addressable audience size — Search has a larger high-intent audience than Retargeting, so it saturates at a higher spend level.

---

## Tools Used
Python · NumPy · pandas · Matplotlib · Seaborn