from typing import List

class WatchlistService:
    _items = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA"]

    @classmethod
    def get_watchlist(cls) -> List[str]:
        return list(cls._items)

    @classmethod
    def add_symbol(cls, symbol: str) -> bool:
        sym = symbol.upper().strip()
        if sym and sym not in cls._items:
            cls._items.append(sym)
            return True
        return False

    @classmethod
    def remove_symbol(cls, symbol: str) -> bool:
        sym = symbol.upper().strip()
        if sym in cls._items:
            cls._items.remove(sym)
            return True
        return False
