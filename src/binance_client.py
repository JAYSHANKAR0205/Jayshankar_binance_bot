import os, time, json, hmac, hashlib, http.client
from urllib.parse import urlencode
from dotenv import load_dotenv

load_dotenv()

class BinanceFuturesClient:
    """Minimal Binance USDT-M Futures HTTP client (no third-party deps)."""
    def __init__(self, api_key: str | None = None, api_secret: str | None = None, *, testnet: bool = False, timeout: int = 30):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = (api_secret or os.getenv("BINANCE_API_SECRET", "")).encode()
        self.host = "testnet.binancefuture.com" if testnet else "fapi.binance.com"
        self.timeout = timeout

    # ---- low level helpers ----
    def _request(self, method: str, path: str, params: dict | None = None, signed: bool = False):
        params = params or {}
        headers = {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            qs = urlencode(params, doseq=True)
            sig = hmac.new(self.api_secret, qs.encode(), hashlib.sha256).hexdigest()
            body = qs + f"&signature={sig}"
            headers["X-MBX-APIKEY"] = self.api_key
        else:
            body = urlencode(params, doseq=True)

        conn = http.client.HTTPSConnection(self.host, timeout=self.timeout)
        if method in ("GET", "DELETE"):
            url = path + (("?" + body) if body else "")
            conn.request(method, url, headers=headers)
        else:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            conn.request(method, path, body=body, headers=headers)

        resp = conn.getresponse()
        data = resp.read()
        conn.close()
        if resp.status >= 400:
            raise RuntimeError(f"HTTP {resp.status}: {data.decode(errors='ignore')}")
        return json.loads(data)

    # ---- public ----
    def exchange_info(self):
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def premium_index(self, symbol: str):
        return self._request("GET", "/fapi/v1/premiumIndex", {"symbol": symbol})

    # ---- signed ----
    def order(self, **params):
        return self._request("POST", "/fapi/v1/order", params, signed=True)

    def cancel_order(self, symbol: str, **params):
        payload = {"symbol": symbol}
        payload.update(params)
        return self._request("DELETE", "/fapi/v1/order", payload, signed=True)

    def get_order(self, symbol: str, **params):
        payload = {"symbol": symbol}
        payload.update(params)
        return self._request("GET", "/fapi/v1/order", payload, signed=True)
