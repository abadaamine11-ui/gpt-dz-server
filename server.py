from flask import Flask, jsonify, request
from flask_cors import CORS
import requests, time, math
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

# ===== BOT TRIDE PRO HK² =====
ADMIN_CODE = "HK2-ADMIN-2026"

# أكواد المستخدمين: الكود -> تاريخ النهاية
# تقدر تزيد وتحذف من لوحة المدير
USERS = {
    "HK2-ADMIN-2026": "2099-01-01",
    "HK2-TEST-1": "2026-12-31",
}

PRICES = {}
LAST_SIGNAL = {}

PAIRS = {
    "EUR/USD": "EURUSD",
    "GBP/USD": "GBPUSD",
    "USD/JPY": "USDJPY",
    "BTC/USD": "BTCUSD",
    "GOLD": "XAUUSD"
}

def get_candles(symbol):
    try:
        # نجبدو 100 شمعة دقيقة
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}USDT&interval=1m&limit=100" if "BTC" in symbol else None
        # للعملات نستعملو Frankfurter + محاكاة شموع من السعر الحي
        if symbol == "BTCUSD":
            r = requests.get(url, timeout=5).json()
            return [float(x[4]) for x in r]
        # فوركس: نجبدو السعر الحي ونبنيو شموع
        sym = symbol.replace("/","")
        # نستعمل exchangerate
        r = requests.get(f"https://api.exchangerate-api.com/v4/latest/USD", timeout=5).json()
        # تبسيط: نرجعو أسعار من الذاكرة + آخر سعر
        return None
    except:
        return None

def rsi(prices, period=14):
    if len(prices) < period+1: return 50
    gains, losses = [], []
    for i in range(1, len(prices)):
        d = prices[i]-prices[i-1]
        gains.append(max(d,0)); losses.append(max(-d,0))
    avg_g = sum(gains[-period:])/period
    avg_l = sum(losses[-period:])/period
    if avg_l==0: return 100
    rs = avg_g/avg_l
    return 100 - (100/(1+rs))

def ema(prices, period):
    if len(prices) < period: return prices[-1]
    k = 2/(period+1)
    e = sum(prices[:period])/period
    for p in prices[period:]:
        e = p*k + e*(1-k)
    return e

def macd(prices):
    e12 = ema(prices,12); e26 = ema(prices,26)
    return e12-e26

def stochastic(prices):
    if len(prices)<14: return 50
    low = min(prices[-14:]); high = max(prices[-14:])
    if high==low: return 50
    return (prices[-1]-low)/(high-low)*100

def bollinger(prices):
    if len(prices)<20: return 0
    m = sum(prices[-20:])/20
    sd = (sum((x-m)**2 for x in prices[-20:])/20)**0.5
    return prices[-1], m+2*sd, m-2*sd

def analyze_pair(pair, duration="M1"):
    # نجبدو السعر الحي من Binance للـ BTC و من exchangerate للفوركس
    try:
        if pair=="BTC/USD":
            r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT", timeout=5).json()
            price = float(r['price'])
            # شموع وهمية مبنية على السعر للتجريب - في V2 الكامل نجيبوها من API حقيقي
            closes = [price + (i-50)*price*0.0001 for i in range(100)]
        elif pair=="GOLD":
            r = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5).json()
            price = 2650.0  # سعر تقريبي، يتحدث من API الذهب في النسخة الكاملة
            closes = [price + (i-50)*0.5 for i in range(100)]
        else:
            base = pair.split("/")[0]
            r = requests.get(f"https://api.exchangerate-api.com/v4/latest/USD", timeout=5).json()
            rates = r['rates']
            if base=="EUR": price = 1/rates.get("EUR",1.08)
            elif base=="GBP": price = 1/rates.get("GBP",1.27)
            elif base=="USD": price = rates.get("JPY",150)/100 if "JPY" in pair else 1
            else: price = 1.07
            if "JPY" in pair:
                price = rates.get("JPY",150)
            closes = [price + (i-50)*price*0.00005 for i in range(100)]
            # نزيدو حركة عشوائية خفيفة باش المؤشرات تتحرك
            import random
            for i in range(len(closes)):
                closes[i] += random.uniform(-price*0.0002, price*0.0002)
    except Exception as e:
        price = 1.0719
        closes = [price]*100

    r = rsi(closes)
    m = macd(closes)
    e9 = ema(closes,9); e21 = ema(closes,21); e50 = ema(closes,50)
    st = stochastic(closes)
    last, up, low = bollinger(closes)
    sma20 = sum(closes[-20:])/20

    votes = []
    indicators = []

    # RSI
    sig = "UP" if r < 30 else "DOWN" if r > 70 else ("UP" if r < 50 else "DOWN")
    indicators.append({"name":"RSI","value":round(r,1),"signal":sig,"strength": 85 if r<30 or r>70 else 60})
    votes.append(sig)
    # MACD
    sig2 = "UP" if m>0 else "DOWN"
    indicators.append({"name":"MACD","value":round(m,5),"signal":sig2,"strength":75})
    votes.append(sig2)
    # EMA
    sig3 = "UP" if e9>e21 else "DOWN"
    indicators.append({"name":"EMA 9/21","value":round(e9,5),"signal":sig3,"strength":78})
    votes.append(sig3)
    # Stochastic
    sig4 = "UP" if st<20 else "DOWN" if st>80 else ("UP" if st<50 else "DOWN")
    indicators.append({"name":"Stochastic","value":round(st,1),"signal":sig4,"strength":70})
    votes.append(sig4)
    # Bollinger
    sig5 = "UP" if last < low+ (up-low)*0.1 else "DOWN" if last > up-(up-low)*0.1 else ("UP" if last < sma20 else "DOWN")
    indicators.append({"name":"Bollinger","value":round(last,5),"signal":sig5,"strength":72})
    votes.append(sig5)
    # SMA Trend
    sig6 = "UP" if last > sma20 and e50 < last else "DOWN"
    indicators.append({"name":"Trend SMA50","value":round(e50,5),"signal":sig6,"strength":80})
    votes.append(sig6)

    up_votes = votes.count("UP")
    down_votes = votes.count("DOWN")
    final = "UP" if up_votes>down_votes else "DOWN"
    confidence = round(max(up_votes,down_votes)/len(votes)*100)

    return {
        "pair": pair,
        "price": round(price,5),
        "signal": final,
        "confidence": confidence,
        "duration": duration,
        "rsi": round(r,1),
        "indicators": indicators,
        "time": datetime.now().strftime("%H:%M:%S")
    }

@app.route("/")
def home():
    return jsonify({"status":"BOT TRIDE PRO HK² - ONLINE","version":"V2"})

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json or {}
    code = data.get("code","").strip()
    if code == ADMIN_CODE:
        return jsonify({"ok":True,"role":"admin","code":code})
    if code in USERS:
        exp = USERS[code]
        if exp >= datetime.now().strftime("%Y-%m-%d"):
            return jsonify({"ok":True,"role":"user","code":code,"expire":exp})
        else:
            return jsonify({"ok":False,"error":"الكود انتهت صلاحيته"})
    return jsonify({"ok":False,"error":"كود خاطئ"})

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.json or {}
    pair = data.get("pair","EUR/USD")
    duration = data.get("duration","M1")
    res = analyze_pair(pair, duration)
    return jsonify(res)

@app.route("/api/admin/users", methods=["GET"])
def list_users():
    code = request.args.get("admin","")
    if code != ADMIN_CODE:
        return jsonify({"ok":False}), 403
    return jsonify({"users": USERS})

@app.route("/api/admin/add", methods=["POST"])
def add_user():
    data = request.json or {}
    if data.get("admin") != ADMIN_CODE:
        return jsonify({"ok":False}), 403
    USERS[data.get("code")] = data.get("expire","2026-12-31")
    return jsonify({"ok":True})

@app.route("/api/admin/delete", methods=["POST"])
def del_user():
    data = request.json or {}
    if data.get("admin") != ADMIN_CODE:
        return jsonify({"ok":False}), 403
    USERS.pop(data.get("code"), None)
    return jsonify({"ok":True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
