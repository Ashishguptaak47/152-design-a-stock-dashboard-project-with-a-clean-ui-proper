from flask import Blueprint, jsonify, request
from app.services.stock_service import StockService, POPULAR_SYMBOLS
from app.services.watchlist_service import WatchlistService

api_bp = Blueprint('api', __name__)

@api_bp.route('/stock/<symbol>', methods=['GET'])
def get_stock(symbol: str):
    period = request.args.get('period', '1mo')
    interval = request.args.get('interval', '1d')
    try:
        data = StockService.fetch_stock_data(symbol, period=period, interval=interval)
        return jsonify({"success": True, "data": data}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@api_bp.route('/search', methods=['GET'])
def search_stock():
    query = request.args.get('q', '').upper().strip()
    results = []
    for sym, name in POPULAR_SYMBOLS.items():
        if query in sym or query in name.upper():
            results.append({"symbol": sym, "name": name})
    if not results and query:
        results.append({"symbol": query, "name": f"{query} Corp"})
    return jsonify({"success": True, "results": results})

@api_bp.route('/watchlist', methods=['GET'])
def list_watchlist():
    symbols = WatchlistService.get_watchlist()
    items = []
    for sym in symbols:
        try:
            data = StockService.fetch_stock_data(sym, period="5d")
            items.append(data["summary"])
        except Exception:
            items.append({"symbol": sym, "name": sym, "price": 0.0, "change": 0.0, "changePercent": 0.0})
    return jsonify({"success": True, "watchlist": items})

@api_bp.route('/watchlist', methods=['POST'])
def add_to_watchlist():
    payload = request.get_json(silent=True) or {}
    symbol = payload.get('symbol', '').upper().strip()
    if not symbol:
        return jsonify({"success": False, "error": "Symbol is required"}), 400
    added = WatchlistService.add_symbol(symbol)
    return jsonify({"success": True, "added": added, "symbol": symbol})

@api_bp.route('/watchlist/<symbol>', methods=['DELETE'])
def remove_from_watchlist(symbol: str):
    removed = WatchlistService.remove_symbol(symbol)
    return jsonify({"success": True, "removed": removed, "symbol": symbol})
