# 🌙 Zippto Night Owl
### Late-Night Orders: Are They Making or Losing Money?

[Click here to explore the Zippto Night Owl Dashboard](https://zippto-night-owl-2sc6fxpi5ewxdbhjbrarpt.streamlit.app/)

## Project Overview

Zippto Night Owl is a data analytics project that investigates the profitability of late-night grocery delivery operations between 12 AM and 4 AM.

The analysis focuses on the period from 28 September 2026 to 22 November 2026, with night orders defined as orders placed between 12 AM and 4 AM IST.

The project analyzes order data across four cities to understand night-time business performance, customer behaviour, delivery efficiency, refunds and the impact of a free-delivery experiment.

## Problem Statement

Late-night delivery may increase customer convenience and order volume, but does it actually generate profit?

This project uses data analysis and an interactive dashboard to identify whether Zippto's late-night operations are financially sustainable.

## Technologies Used

- Python
- Pandas and NumPy
- Streamlit
- Plotly
- Git and GitHub

## Key Business Findings

- Night orders account for **16.89%** of delivered orders since launch.
- Night average order value: **₹475.08**.
- Day average order value: **₹575.30**.
- Night contribution margin: **-₹24.36 per order**.
- Day contribution margin: **₹94.88 per order**.
- Night repeat customer rate: **85.72%**.
- Night refund rate: **2.72%**, compared with 1.81% during the day.
- Free delivery experiment showed a **14.85% increase** in night orders per assigned user compared with control.
- The free-delivery experiment showed increased night-order frequency, but this does not establish an improvement in profitability.

## City-wise Night Contribution Margin

| City | Contribution Margin per Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |
| Mumbai | -₹12.34 |

Hyderabad has the weakest night-time contribution margin, while Bengaluru performs comparatively better.

## Project Features

- Data cleaning and preprocessing
- Duplicate and test-order removal
- Timestamp conversion to IST
- Night versus day business analysis
- Contribution margin calculation
- City-wise profitability comparison
- Refund analysis
- Free-delivery experiment analysis
- Interactive Streamlit dashboard

## How to Run the Project

1. Clone this repository:

   `git clone https://github.com/aarabhibhat/zippto-night-owl.git`

2. Navigate to the project folder:

   `cd zippto-night-owl`

3. Install the required libraries:

   `pip install pandas numpy plotly streamlit`

4. Run the data cleaning script if you want to regenerate the cleaned dataset:

   `python data_cleaning.py`

5. Start the dashboard:

   `streamlit run app.py`

## Business Recommendation

Zippto should improve night-time unit economics before expanding late-night operations. Particular attention should be given to Hyderabad and Gurugram, where night orders generate the highest losses per order.

## Conclusion

The analysis shows that late-night delivery has strong repeat customer usage and higher on-time performance, but its current contribution margin is negative. Business growth should focus on improving profitability rather than increasing order volume alone.

---

**Project:** Zippto Night Owl  
**Author:** Aarabhi Bhat