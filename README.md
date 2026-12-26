# Zippto Night Owl: are late-night orders making or losing money?
**Answer: losing.** Night contribution is -₹21.52 per order vs +₹97.17 by day. Recommendation: modify (end free delivery, keep Bengaluru and Mumbai, shrink or stop Gurugram and Hyderabad nights).

Report: `reports/Zippto_Night_Owl_Report.pdf` (page 1 is the CFO memo). Live dashboard: _add your Streamlit link here_.

## Key results
| # | Question | Answer |
|---|---|---|
| 1 | Delivered orders | 316,981 |
| 2 | Net GMV since launch | Bengaluru ₹32,123,772; Mumbai ₹29,164,027; Gurugram ₹17,017,373; Hyderabad ₹16,815,853 |
| 3 | Night share | 16.89% |
| 4 | AOV night / day | ₹475.08 / ₹575.30 |
| 5 | On-time night / day | 80.31% / 66.58% |
| 6 | Contribution per order night / day | -₹21.52 / ₹97.17 |
| 7 | Worst night city | Hyderabad (-₹52.14) |
| 8 | Night repeat rate | 85.72% |
| 9 | Refund rate night / day | 2.72% / 1.81% |
| 10 | Duplicate rows removed | 3,702 |
| 11 | UTC rows | 102,224 |
| 12 | Night orders per user control / free | 0.650 / 0.747 (+14.85%) |

Queries: `sql/02_questions.sql` and the report's answer table.

![Dashboard](visuals/dash_1_overview.png)

## Run
1. `pip install -r requirements-dev.txt`
2. Unzip the competition dataset into `data/raw/`
3. `python src/analysis.py` (cleans, answers, experiment, charts)
4. `python src/validate.py` (independent check)
5. `python src/report.py`
6. `streamlit run dashboard/app.py`

Data dictionary: `DATA_DICTIONARY.md`.

## Layout
`sql/` cleaning and 12 queries (DuckDB) · `src/` Python · `dashboard/` app · `notebooks/` walkthrough · `data/` cleaned parquet · `reports/`, `visuals/`
