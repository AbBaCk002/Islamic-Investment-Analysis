# Halal Stock Screening & Risk Analysis (study project)

A beginner project that screens large US stocks with the AAOIFI Shari'ah Standard No. 21 (2004 edition),
measures price risk, and ranks the companies that pass.
It is a learning tool: NOT a fatwa and NOT investment advice.

## What it does
1. `sharia_screening_16.py`: reads a hand-collected table of 10-K figures and calculates
   debt / market cap, cash / market cap, non-monetary assets / total assets and impure income / revenue.
   Each company gets a tier: A (pure), B (passes all tests), Excluded, or Unchecked.
   It also computes a "margin of safety" (distance to the nearest limit), merges the screening
   with the risk table, and ranks the companies that passed by ROE, P/E, margin of safety
   and volatility (equal weights).
2. `portfolio16_risk.py`: reads daily prices (one Excel sheet per company) and calculates
   annualized volatility and maximum drawdown for 10 stocks, with a chart (`risk_metrics.png`).

## Data
- Financial figures: SEC EDGAR 10-K filings, FY2025 column (fiscal year ends differ by company).
  See `Companies_information_EDGAR_2025.xlsx`.
- Risk metrics are computed from Stooq daily prices (2023-10-01 to 2026-10-09).
  The raw price files are not included. `risk_summary.xlsx` (my computed output) is included
  so the screening script runs without them.
- Business_Check and Ethics_Flag are my own manual notes (Pass / Review / Fail), not rulings.

## How to run
    pip install pandas matplotlib openpyxl

Run `sharia_screening_16.py`: it reads `risk_summary.xlsx` and `Companies_information_EDGAR_2025.xlsx`
from the same folder. To recompute the risk table, use your own price file (one sheet per company,
with Date and Close columns), name it `Companies_Information_Stooq.xlsx`, and run `portfolio16_risk.py` first.

## Key results
Risk (annualized volatility / max drawdown): TSLA 57.96% / -53.77%, NVDA 46.71% / -36.89%,
META 38.29% / -34.21%, AMZN 32.11% / -30.88%, GOOGL 30.55% / -29.89%, AAPL 26.75% / -33.36%,
MSFT 26.24% / -34.91%, WMT 23.14% / -23.52%, JPM 23.09% / -24.89%, V 20.27% / -20.84%.

Screening (4 companies so far): AAPL, MSFT, NVDA = tier B; JPM = Excluded (conventional bank).
Ranking of the three that passed (lower is better): AAPL 1.25, MSFT 2.00, NVDA 2.75.

## Limitations
- Only 4 companies screened; one fiscal year; manual data entry.
- Apple's impure income is not disclosed (treated as "Unknown", flagged for review).
- Apple's ROE is inflated by share buybacks. Equal weights are an assumption, not a recommendation.
- Based on the 2004 edition of the standard. Later amendments are not applied
  (they reportedly changed the non-monetary asset test).
- The risk window (2023-10 to 2026-10) extends beyond the 2025 balance-sheet dates used for the screening.

## Sample output
```
  Ticker Tier  ROE_pct  PE_Ratio  Final_Score
0   AAPL    B   151.91     34.18         1.25
1   MSFT    B    29.65     36.47         2.00
2   NVDA    B    91.87     48.51         2.75
```
