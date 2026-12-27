import os
import time
import json
import hmac
import hashlib
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Set these as Environment Variables on your Indian server
API_KEY = os.environ.get("DELTA_API_KEY", "").strip()
API_SECRET = os.environ.get("DELTA_API_SECRET", "").strip()
BRIDGE_PIN = os.environ.get("BRIDGE_PIN", "1234").strip()
# Default is "testnet" (Demo). Change to "live" ONLY when ready for real money.
DELTA_MODE = os.environ.get("DELTA_MODE", "testnet").strip().lower()

BASE_URL = (
    "https://api.india.delta.exchange"
    if DELTA_MODE == "live"
    else "https://cdn-ind.testnet.deltaex.org"
)


def delta_request(method, path, query="", body_dict=None):
    if not API_KEY or not API_SECRET:
        return {"success": False, "error": "DELTA_API_KEY / DELTA_API_SECRET not set on server."}, 400
    ts = str(int(time.time()))
    payload = json.dumps(body_dict, separators=(",", ":")) if body_dict else ""
    sig_data = method.upper() + ts + path + query + payload
    signature = hmac.new(
        API_SECRET.encode("utf-8"),
        sig_data.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    headers = {
        "api-key": API_KEY,
        "timestamp": ts,
        "signature": signature,
        "User-Agent": "aetherbotai-personal-bridge",
        "Content-Type": "application/json",
    }
    url = BASE_URL + path + query
    try:
        resp = requests.request(
            method.upper(),
            url,
            headers=headers,
            data=payload if payload else None,
            timeout=12,
        )
        try:
            data = resp.json()
        except Exception:
            data = {"success": False, "raw": resp.text[:400]}
        return data, resp.status_code
    except Exception as e:
        return {"success": False, "error": str(e)}, 502


def check_pin():
    pin = request.headers.get("X-Bridge-Pin", "").strip()
    return pin == BRIDGE_PIN


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "ok": True,
        "mode": DELTA_MODE,
        "base_url": BASE_URL,
        "keys_configured": bool(API_KEY and API_SECRET),
    })


@app.route("/my-ip", methods=["GET"])
def my_ip():
    try:
        ip = requests.get("https://api.ipify.org?format=json", timeout=6).json().get("ip", "unknown")
    except Exception as e:
        ip = f"error: {e}"
    return jsonify({"ip": ip, "note": "Paste this IP into Delta Exchange India > API Management > IP Whitelist"})


@app.route("/positions", methods=["GET"])
def positions():
    if not check_pin():
        return jsonify({"success": False, "error": "Invalid Bridge PIN"}), 401
    pos_data, pos_code = delta_request("GET", "/v2/positions/margined")
    bal_data, _ = delta_request("GET", "/v2/wallet/balances")
    return jsonify({
        "mode": DELTA_MODE,
        "positions": pos_data.get("result", []) if isinstance(pos_data, dict) else [],
        "balances": bal_data.get("result", []) if isinstance(bal_data, dict) else [],
        "raw_pos_ok": pos_data.get("success", False) if isinstance(pos_data, dict) else False,
        "error": pos_data.get("error") if isinstance(pos_data, dict) else None,
    }), (200 if pos_code == 200 else pos_code)


@app.route("/order", methods=["POST"])
def place_order():
    if not check_pin():
        return jsonify({"success": False, "error": "Invalid Bridge PIN"}), 401
    req = request.get_json(silent=True) or {}
    symbol = str(req.get("product_symbol", "BTCUSD")).upper().strip()
    side = str(req.get("side", "")).lower().strip()
    size = int(req.get("size", 1))
    if side not in ("buy", "sell"):
        return jsonify({"success": False, "error": "side must be buy or sell"}), 400
    if size < 1:
        return jsonify({"success": False, "error": "size must be >= 1"}), 400

    body = {
        "product_symbol": symbol,
        "size": size,
        "side": side,
        "order_type": "market_order",
    }
    data, code = delta_request("POST", "/v2/orders", body_dict=body)
    return jsonify({"mode": DELTA_MODE, "request": body, "delta": data}), (200 if code in (200, 201) else code)


@app.route("/close", methods=["POST"])
def close_positions():
    if not check_pin():
        return jsonify({"success": False, "error": "Invalid Bridge PIN"}), 401
    body = {"close_all_portfolio": True, "close_all_isolated": True}
    data, code = delta_request("POST", "/v2/positions/close_all", body_dict=body)
    return jsonify({"mode": DELTA_MODE, "delta": data}), (200 if code in (200, 201) else code)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
