import pytest
import pandas as pd
import numpy as np
from app import create_app
from app.services.indicators import compute_rsi, compute_macd, compute_bollinger_bands, enrich_technical_indicators
from app.services.stock_service import StockService
from app.services.watchlist_service import WatchlistService

@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    with app.test_client() as client:
        yield client

def test_index_view(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'APEX' in response.data
    assert b'ApexStock' in response.data

def test_indicator_calculations():
    prices = pd.Series([10.0, 11.0, 12.0, 11.5, 12.5, 13.0, 12.8, 14.0, 14.5, 15.0, 14.8, 15.5, 16.0, 16.5, 17.0])
    rsi = compute_rsi(prices, period=5)
    assert len(rsi) == len(prices)
    assert (rsi >= 0).all() and (rsi <= 100).all()

    macd = compute_macd(prices, fast=4, slow=8, signal=3)
    assert 'macd' in macd and 'signal' in macd and 'hist' in macd
    assert len(macd['macd']) == len(prices)

    bb = compute_bollinger_bands(prices, period=5)
    assert (bb['upper'] >= bb['lower']).all()

def test_stock_service_data():
    data = StockService.fetch_stock_data('AAPL', period='1mo')
    assert 'summary' in data
    assert 'history' in data
    summary = data['summary']
    assert summary['symbol'] == 'AAPL'
    assert summary['price'] > 0
    assert len(data['history']) > 0
    assert 'rsi14' in data['history'][0]

def test_api_stock_endpoint(client):
    res = client.get('/api/stock/MSFT?period=1mo')
    assert res.status_code == 200
    body = res.get_json()
    assert body['success'] is True
    assert body['data']['summary']['symbol'] == 'MSFT'

def test_api_search_endpoint(client):
    res = client.get('/api/search?q=NVDA')
    assert res.status_code == 200
    body = res.get_json()
    assert body['success'] is True
    assert any(item['symbol'] == 'NVDA' for item in body['results'])

def test_watchlist_workflow(client):
    test_sym = 'INTC'
    post_res = client.post('/api/watchlist', json={"symbol": test_sym})
    assert post_res.status_code == 200
    assert test_sym in WatchlistService.get_watchlist()

    del_res = client.delete(f'/api/watchlist/{test_sym}')
    assert del_res.status_code == 200
    assert test_sym not in WatchlistService.get_watchlist()
