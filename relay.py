from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

@app.route("/send_signal", methods=["POST"])
def send_signal():
    try:
        data = request.get_json(force=True)

        if not BOT_TOKEN or not CHAT_ID:
            return jsonify({"error": "BOT_TOKEN ya CHAT_ID env var set nahi hai"}), 500

        icon = "🟢" if data.get("direction") == "LONG" else "🔴"
        buy_pct = data.get("buy_pct", 50)
        cond = data.get("conditions", {})

        text = (
            f"{icon} <b>TRADING SIGNAL ALERT</b> {icon}\n\n"
            f"<b>Direction:</b> {data.get('direction', 'N/A')}\n"
            f"<b>Price:</b> ${data.get('price', 0):.1f}\n"
            f"<b>Time:</b> {data.get('time', '')} UTC\n"
            f"<b>Confidence:</b> {data.get('passed', 0)}/5\n\n"
            f"<b>Volume:</b> {data.get('trades', 0)} trades/min\n"
            f"<b>Buy:</b> {buy_pct:.0f}% | <b>Sell:</b> {100 - buy_pct:.0f}%\n\n"
            f"<b>CHECKLIST:</b>\n"
            f"{'✅' if cond.get('alignment') else '❌'} Alignment\n"
            f"{'✅' if cond.get('pressure') else '❌'} Pressure\n"
            f"{'✅' if cond.get('volume') else '❌'} Volume\n"
            f"{'✅' if cond.get('strength') else '❌'} Strength\n"
            f"{'✅' if cond.get('veto') else '❌'} 1H Veto\n\n"
            f"<i>Your Python Engine</i>"
        )

        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
        r = requests.post(url, data=payload, timeout=15)

        if r.status_code == 200:
            return jsonify({"status": "success"}), 200
        return jsonify({"status": "error", "detail": r.text}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/")
def home():
    return "Telegram Relay chal raha hai! 🔄", 200
