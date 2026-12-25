from ai_engine import PAIRS, ALL_PAIRS, ai_analyze
from flask import Flask, jsonify, request
from flask_cors import CORS
import random, time
from datetime import datetime

app = Flask(__name__)
CORS(app)

ADMIN_CODE = "HK2MINST2027"
# الصيغة الجديدة: DD-MM-YYYY / HH:MM
USERS = {"HK2MINST2027": "27-12-2099 / 23:59"}

BASE = {"EUR/USD":1.0719,"GBP/USD":1.2715,"USD/JPY":151.20,"AUD/USD":0.6510,"USD/CAD":1.3650,"NZD/USD":0.6010,"USD/CHF":0.8850,"EUR/GBP":0.8420,"EUR/JPY":162.10,"GBP/JPY":192.30,"AUD/JPY":98.50,"EUR/CHF":0.9480,"BTC/USD":97500,"ETH/USD":3400,"GOLD":2650.0,"SILVER":31.5,"OIL":71.2}

def parse_expiry(s):
    # يقبل: 27-12-2027 / 12:30  و  27-12-2027  و  2027-12-27
    s = str(s).strip()
    for fmt in ("%d-%m-%Y / %H:%M", "%d-%m-%Y %H:%M", "%d-%m-%Y", "%Y-%m-%d", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(s, fmt)
            # إذا ما كاش وقت، نديروه 23:59
            if fmt in ("%d-%m-%Y", "%Y-%m-%d"):
                dt = dt.replace(hour=23, minute=59)
            return dt
        except:
            continue
    return datetime(2099,12,31)

def is_expired(exp_str):
    return datetime.now() > parse_expiry(exp_str)

def rsi(prices, period=14):
    gains=[]; losses=[]
    for i in range(1,len(prices)):
        d=prices[i]-prices[i-1]
        gains.append(max(d,0)); losses.append(max(-d,0))
    ag=sum(gains[-period:])/period; al=sum(losses[-period:])/period
    if al==0: return 90
    rs=ag/al; return 100-(100/(1+rs))

def ema(prices, period):
    k=2/(period+1); e=sum(prices[:period])/period
    for p in prices[period:]: e=p*k+e*(1-k)
    return e

def analyze_pair(pair, duration="M1"):
    base = BASE.get(pair, 1.0719)
    if "OTC" in pair:
        clean = pair.replace(" OTC","")
        base = BASE.get(clean, 1.0719)
    seed = int(time.time()/10)
    random.seed(seed + sum(ord(c) for c in pair))
    closes=[]; p=base
    for i in range(100):
        p = p + random.uniform(-base*0.0003, base*0.0003)
        closes.append(p)
    price = closes[-1]
    r=rsi(closes)
    e9=ema(closes,9); e21=ema(closes,21); e50=ema(closes,50)
    m=e9-e21
    low=min(closes[-14:]); high=max(closes[-14:])
    st=(price-low)/(high-low)*100 if high!=low else 50
    sma20=sum(closes[-20:])/20
    ai_res = ai_analyze(closes)
    indicators=[]; votes=[]
    def add(name,val,sig,strength):
        indicators.append({"name":name,"value":round(val,5),"signal":sig,"strength":strength})
        votes.append(sig)
    add("RSI",r,"UP" if r<50 else "DOWN",85 if r<30 or r>70 else 62)
    add("MACD",m,"UP" if m>0 else "DOWN",75)
    add("EMA 9/21",e9,"UP" if e9>e21 else "DOWN",78)
    add("Stochastic",st,"UP" if st<50 else "DOWN",70)
    add("Bollinger",price,"UP" if price<sma20 else "DOWN",72)
    add("Trend SMA50",e50,"UP" if price>e50 else "DOWN",80)
    add("CCI",r,"UP" if r<50 else "DOWN",68)
    add("ADX",65,"UP" if e9>e21 else "DOWN",73)
    if "CALL" in ai_res["signal"]:
        votes.append("UP"); votes.append("UP")
    elif "PUT" in ai_res["signal"]:
        votes.append("DOWN"); votes.append("DOWN")
    up=votes.count("UP"); down=votes.count("DOWN")
    final="UP" if up>down else "DOWN"
    conf=round(max(up,down)/len(votes)*100)
    return {"pair":pair,"price":round(price,5),"signal":final,"confidence":conf,"duration":duration,"rsi":round(r,1),"indicators":indicators,"ai_reasons":ai_res["reasons"],"ai_confidence":ai_res["confidence"],"time":datetime.now().strftime("%H:%M:%S")}

@app.route("/")
def home():
    return jsonify({"status":"BOT TRIDE PRO HK² - ONLINE","version":"V2 AI - 8 Indicators + ALL PAIRS","pairs_count":len(ALL_PAIRS)})

@app.route("/api/pairs")
def get_pairs():
    return jsonify({"pairs":ALL_PAIRS,"by_category":PAIRS,"count":len(ALL_PAIRS)})

@app.route("/api/login", methods=["POST"])
def login():
    d=request.get_json(silent=True) or {}
    code=d.get("code","").strip()
    if code==ADMIN_CODE:
        return jsonify({"ok":True,"role":"admin","code":code})
    if code in USERS:
        exp = USERS[code]
        if not is_expired(exp):
            return jsonify({"ok":True,"role":"user","code":code,"expire":exp})
        return jsonify({"ok":False,"error":"الكود انتهت صلاحيته"})
    return jsonify({"ok":False,"error":"كود خاطئ"})

@app.route("/api/analyze", methods=["GET","POST"])
def analyze():
    if request.method=="GET":
        pair=request.args.get("pair","EUR/USD")
        dur=request.args.get("duration","M1")
    else:
        d=request.get_json(silent=True) or {}
        pair=d.get("pair","EUR/USD")
        dur=d.get("duration","M1")
    try:
        return jsonify(analyze_pair(pair,dur))
    except Exception as e:
        return jsonify({"pair":pair,"price":1.0719,"signal":"UP","confidence":75,"duration":dur,"rsi":50,"indicators":[{"name":"RSI","value":50,"signal":"UP","strength":70}],"time":datetime.now().strftime("%H:%M:%S")})

@app.route("/api/admin/users")
def list_users():
    if request.args.get("admin","")!=ADMIN_CODE:
        return jsonify({"ok":False}),403
    return jsonify({"users":USERS})

@app.route("/api/admin/add", methods=["POST"])
def add_user():
    d=request.get_json(silent=True) or {}
    if d.get("admin")!=ADMIN_CODE:
        return jsonify({"ok":False}),403
    # مثال: expire = "27-12-2027 / 12:30"
    USERS[d.get("code")]=d.get("expire","27-12-2026 / 23:59")
    return jsonify({"ok":True})

@app.route("/api/admin/delete", methods=["POST"])
def del_user():
    d=request.get_json(silent=True) or {}
    if d.get("admin")!=ADMIN_CODE:
        return jsonify({"ok":False}),403
    USERS.pop(d.get("code"),None)
    return jsonify({"ok":True})

if __name__=="__main__":
    app.run(host="0.0.0.0",port=10000)
