"""Hardcoded peer lists per ticker for the comps section."""

PEERS = {
    "JPM": ["BAC", "WFC", "C", "GS", "MS"],
    "AAPL": ["MSFT", "GOOGL", "META", "AMZN", "NVDA"],
    "MSFT": ["AAPL", "GOOGL", "META", "AMZN", "ORCL"],
}


def get_peers(ticker: str) -> list[str]:
    return PEERS.get(ticker.upper(), [])
