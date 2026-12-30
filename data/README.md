# Data

Notebooks read cached tables from `data/processed/`. Refresh them with:

```bash
python scripts/download_data.py
```

| Source | What we pull | Why it is here |
|--------|----------------|----------------|
| Yahoo Finance | Adjusted closes for multi-asset ETFs, sector SPDRs, and five single names | Prices, returns, covariance, PCA |
| Ken French Data Library | Daily Fama–French 5 factors plus momentum | Least squares, CAPM, factor models |
| FRED | 2y/10y yields, curve slope, VIX, fed funds, high-yield OAS | Rates and risk overlays |

Raw files land in `data/raw/` and stay out of git. Processed parquet/csv snapshots are committed so a clone can run the notebooks offline.

These series are for study. They are not a live trading feed, and Yahoo Finance is not a vendor of record.
