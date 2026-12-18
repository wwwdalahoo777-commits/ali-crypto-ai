import time
import json
import urllib.request
import urllib.parse
from datetime import datetime

API = "https://apiv2.nobitex.ir"

COINS = {
    "BTCIRT": "بیت کوین",
    "ETHIRT": "اتریوم"
}

def get_candles(symbol):
    now = int(time.time())
    params = urllib.parse.urlencode({
        "symbol": symbol,
        "resolution": "15",
        "to": now,
        "countback": 100
    })

    url = f"{API}/market/udf/history?{params}"

    with urllib.request.urlopen(url, timeout=20) as response:
        return json.loads(response.read())

def ema(values, period):
    result = values[0]
    multiplier = 2 / (period + 1)

    for value in values[1:]:
        result = value * multiplier + result * (1 - multiplier)

    return result

def analyze(symbol, name):
    data = get_candles(symbol)

    if data.get("s") != "ok":
        print(name, "داده دریافت نشد")
        return

    closes = [float(x) for x in data["c"]]
    volumes = [float(x) for x in data["v"]]

    if len(closes) < 40:
        print(name, "داده کافی نیست")
        return

    changes = [
        closes[i] - closes[i-1]
        for i in range(len(closes)-14, len(closes))
    ]

    gains = sum(max(x, 0) for x in changes) / 14
    losses = sum(max(-x, 0) for x in changes) / 14

    rsi = 100 if losses == 0 else 100 - 100 / (1 + gains / losses)

    macd = ema(closes, 12) - ema(closes, 26)
    signal = ema(closes[-35:], 9)

    volume_now = volumes[-1]
    volume_avg = sum(volumes[-21:-1]) / 20

    print("\n----------------------")
    print("ALI CRYPTO AI")
    print("ارز:", name)
    print("قیمت:", closes[-1])
    print("RSI:", round(rsi, 2))
    print("MACD:", round(macd, 2))
    print("حجم:", round(volume_now, 4))

    if rsi < 30:
        print("وضعیت RSI: اشباع فروش")
    elif rsi > 70:
        print("وضعیت RSI: اشباع خرید")
    else:
        print("وضعیت RSI: متعادل")

    if macd > signal:
        print("وضعیت روند: صعودی")
    else:
        print("وضعیت روند: نزولی")

    if volume_now > volume_avg:
        print("حجم معاملات: بالاتر از میانگین")
    else:
        print("حجم معاملات: پایین تر از میانگین")

    print("----------------------")

while True:
    print("\nزمان بررسی:", datetime.now())

    for symbol, name in COINS.items():
        try:
            analyze(symbol, name)
        except Exception as error:
            print("خطا:", error)

    print("بررسی بعدی 15 دقیقه دیگر")
    time.sleep(900)
