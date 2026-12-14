# ApexStock - Modern Stock Analytics Dashboard

A lightweight, responsive Stock Market Dashboard built with Python, Flask, Chart.js, and Tailwind CSS. It provides real-time market overviews, interactive financial charts, key technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands), and watchlist management with resilient offline fallback support.

## Features
- **Interactive Financial Charts**: Interactive price tracking (Area/Line) and volume bars with flexible timeframes (`1D`, `1W`, `1M`, `6M`, `1Y`, `5Y`).
- **Technical Indicators**: Real-time calculation of RSI (14), SMA (20, 50), EMA (12, 26), Bollinger Bands, and MACD.
- **Market Metrics**: Real-time summary including Day High/Low, 52-Week Range, Market Cap, P/E Ratio, and Volume.
- **Watchlist & Quick Switching**: Add, view, and remove tickers from an interactive sidebar watchlist.
- **Resilient Data Engine**: Live Yahoo Finance connectivity via `yfinance` with an automatic algorithmic fallback generator for offline or rate-limited environments.

## Project Structure
```text
.
├── app/
│   ├── __init__.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── api.py
│   │   └── views.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── indicators.py
│   │   ├── stock_service.py
│   │   └── watchlist_service.py
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/dashboard.js
│   └── templates/
│       └── index.html
├── tests/
│   └── test_main.py
├── main.py
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python main.py
```
Navigate to `http://127.0.0.1:5000` in your web browser.

### 3. Run Tests
```bash
pytest tests/
```
