import os
import time
import requests

from dotenv import load_dotenv
from web3 import Web3

# ==========================================
# LOAD ENV
# ==========================================

load_dotenv()

RPC_URL = os.getenv("RPC_URL")
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

if not RPC_URL:
    raise ValueError("RPC_URL tidak ditemukan di .env")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN tidak ditemukan di .env")

if not CHAT_ID:
    raise ValueError("CHAT_ID tidak ditemukan di .env")

# ==========================================
# CONFIG
# ==========================================

THRESHOLD_GWEI = 0.1
CHECK_INTERVAL = 30

# ==========================================
# WEB3
# ==========================================

w3 = Web3(Web3.HTTPProvider(RPC_URL))

# supaya tidak spam
alert_sent = False

# ==========================================
# TELEGRAM
# ==========================================

def send_telegram(message):
    try:
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={
                "chat_id": CHAT_ID,
                "text": message
            },
            timeout=15
        )
    except Exception as e:
        print("Telegram Error:", e)

# ==========================================
# MAIN
# ==========================================

print("ETH Base Fee Monitor Started")

while True:
    try:
        block = w3.eth.get_block("latest")

        base_fee_gwei = float(
            Web3.from_wei(
                block["baseFeePerGas"],
                "gwei"
            )
        )

        print(
            f"Block {block['number']} | "
            f"Base Fee: {base_fee_gwei:.6f} gwei"
        )

        if base_fee_gwei <= THRESHOLD_GWEI:

            if not alert_sent:
                send_telegram(
                    "🚨 ETH GAS ALERT 🚨\n\n"
                    f"Base Fee: {base_fee_gwei:.6f} gwei\n"
                    f"Threshold: {THRESHOLD_GWEI} gwei\n"
                    f"Block: {block['number']}"
                )

                alert_sent = True

        else:
            alert_sent = False

        time.sleep(CHECK_INTERVAL)

    except Exception as e:
        print("Error:", e)
        time.sleep(10)
