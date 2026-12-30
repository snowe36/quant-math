"""Tickers and series used by the download script and notebooks."""

ETF_UNIVERSE = {
    "SPY": "US large-cap equity",
    "QQQ": "Nasdaq-100",
    "IWM": "US small-cap equity",
    "EFA": "Developed ex-US equity",
    "EEM": "Emerging-market equity",
    "TLT": "Long Treasuries",
    "IEF": "Intermediate Treasuries",
    "LQD": "Investment-grade credit",
    "HYG": "High-yield credit",
    "GLD": "Gold",
    "DBC": "Broad commodities",
    "VNQ": "US REITs",
}

SECTOR_ETFS = {
    "XLB": "Materials",
    "XLE": "Energy",
    "XLF": "Financials",
    "XLI": "Industrials",
    "XLK": "Technology",
    "XLP": "Staples",
    "XLU": "Utilities",
    "XLV": "Health care",
    "XLY": "Discretionary",
    "XLRE": "Real estate",
    "XLC": "Communications",
}

SINGLE_NAMES = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "JPM": "JPMorgan",
    "XOM": "Exxon Mobil",
    "JNJ": "Johnson & Johnson",
}

FRED_SERIES = {
    "DGS10": "10-year Treasury yield",
    "DGS2": "2-year Treasury yield",
    "T10Y2Y": "10y minus 2y Treasury spread",
    "VIXCLS": "CBOE VIX",
    "FEDFUNDS": "Effective federal funds rate",
    "BAMLH0A0HYM2": "ICE BofA US high-yield OAS",
}

START = "2015-01-01"
