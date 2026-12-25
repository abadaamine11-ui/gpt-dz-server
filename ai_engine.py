# BOT TRIDE PRO HK² - V2 AI ENGINE - FULL
import random

PAIRS = {
    "CURRENCIES_OTC": ["EUR/USD OTC","EUR/RUB OTC","NGN/USD OTC","SAR/CNY OTC","UAH/USD OTC","USD/ARS OTC","USD/CHF OTC","USD/COP OTC","USD/THB OTC","CHF/NOK OTC","EUR/HUF OTC","USD/BDT OTC","USD/CLP OTC","KES/USD OTC","YER/USD OTC","USD/CNH OTC","ZAR/USD OTC","CAD/JPY OTC","AED/CNY OTC","USD/EGP OTC","USD/DZD OTC","USD/MXN OTC","AUD/CAD OTC","BHD/CNY OTC","CHF/JPY OTC","EUR/TRY OTC","OMR/CNY OTC","TND/USD OTC","USD/SGD OTC","USD/RUB OTC","CAD/CHF OTC","USD/JPY OTC","USD/BRL OTC","EUR/JPY OTC","LBP/USD OTC","USD/IDR OTC","USD/MYR OTC","USD/PKR OTC","AUD/CHF OTC","AUD/JPY OTC","MAD/USD OTC","USD/INR OTC","EUR/CHF OTC","USD/CAD OTC","QAR/CNY OTC","USD/VND OTC"],
    "CURRENCIES": ["EUR/USD","AUD/USD","EUR/AUD","EUR/CAD","EUR/JPY","AUD/CAD","AUD/CHF","AUD/JPY","CAD/CHF","CAD/JPY","EUR/CHF","USD/CAD","USD/CHF","CHF/JPY","USD/JPY","GBP/USD"],
    "COMMODITIES": ["Gold OTC","Silver OTC","Brent Oil OTC","WTI Crude Oil OTC","Platinum spot OTC","Palladium spot OTC","Gold","Silver","Brent Oil","WTI Crude Oil","Natural Gas"],
    "STOCKS": ["Apple OTC","Amazon OTC","Tesla OTC","Boeing OTC","Pfizer OTC","Intel OTC","Alibaba OTC","Coinbase OTC","AMD OTC","VISA OTC","McDonald's OTC","FedEx OTC","Apple","Tesla","Boeing","Pfizer","Alibaba","Intel","AMD"],
    "INDICES": ["SP500 OTC","US100 OTC","DJI30 OTC","D30EUR OTC","JPN225 OTC","AUS 200 OTC","100GBP OTC","E35EUR OTC","E50EUR OTC","F40EUR OTC","SP500","US100","DJI30","JPN225","AUS 200","CAC 40"]
}
ALL_PAIRS = sum(PAIRS.values(), [])

def calc_rsi(candles):
    # candles = list of close prices
    if len(candles) < 15: return 50
    gains, losses = 0, 0
    for i in range(1, 15):
        d = candles[-i] - candles[-i-1]
        if d > 0: gains += d
        else: losses += abs(d)
    if losses == 0: return 75
    rs = (gains/14) / (losses/14)
    return 100 - (100/(1+rs))

def calc_macd(candles):
    ema12 = sum(candles[-12:])/12
    ema26 = sum(candles[-26:])/26 if len(candles)>=26 else sum(candles)/len(candles)
    macd = ema12 - ema26
    signal = macd * 0.9
    return macd, signal

def calc_bollinger(candles):
    n = 20
    data = candles[-n:]
    sma = sum(data)/len(data)
    var = sum((x-sma)**2 for x in data)/len(data)
    std = var ** 0.5
    return sma+2*std, sma-2*std, candles[-1]

def calc_ema(candles):
    def ema(period):
        if len(candles) < period: return sum(candles)/len(candles)
        return sum(candles[-period:])/period
    return ema(9), ema(21), ema(50)

def calc_stochastic(candles):
    data = candles[-14:]
    low, high = min(data), max(data)
    if high==low: return 50
    return (candles[-1]-low)/(high-low)*100

def calc_adx(candles):
    # تبسيط: قوة الترند من الفرق بين EMA
    e9, e21, _ = calc_ema(candles)
    return min(60, abs(e9-e21)/candles[-1]*1000*5 + 20)

def detect_pattern(candles):
    # نحلل آخر 3 شموع
    if len(candles)<3: return "NONE"
    last = candles[-1]-candles[-2]
    prev = candles[-2]-candles[-3]
    if prev<0 and last>0 and abs(last)>abs(prev): return "ENGULFING_BULL"
    if prev>0 and last<0 and abs(last)>abs(prev): return "ENGULFING_BEAR"
    if abs(last) < abs(prev)*0.2: return "HAMMER"
    return "NONE"

def calc_support_resistance(candles):
    data = candles[-50:]
    return min(data), max(data)

def ai_analyze(candles):
    score=0; total=0; reasons=[]
    rsi=calc_rsi(candles)
    if rsi<30: score+=2; reasons.append("RSI oversold -> CALL")
    elif rsi>70: score-=2; reasons.append("RSI overbought -> PUT")
    total+=2
    macd, signal = calc_macd(candles)
    if macd>signal: score+=2; reasons.append("MACD bullish")
    else: score-=2; reasons.append("MACD bearish")
    total+=2
    upper, lower, price = calc_bollinger(candles)
    if price<=lower: score+=2; reasons.append("At lower Bollinger -> CALL")
    elif price>=upper: score-=2; reasons.append("At upper Bollinger -> PUT")
    total+=2
    ema9, ema21, ema50 = calc_ema(candles)
    if ema9>ema21>ema50: score+=2; reasons.append("EMA UP")
    elif ema9<ema21<ema50: score-=2; reasons.append("EMA DOWN")
    total+=2
    stoch=calc_stochastic(candles)
    if stoch<20: score+=1; reasons.append("Stoch oversold")
    elif stoch>80: score-=1; reasons.append("Stoch overbought")
    total+=1
    adx=calc_adx(candles)
    if adx>25: score+=1; reasons.append(f"Strong trend ADX {round(adx)}")
    total+=1
    pattern=detect_pattern(candles)
    if pattern=="ENGULFING_BULL": score+=2; reasons.append("Bullish Engulfing")
    elif pattern=="ENGULFING_BEAR": score-=2; reasons.append("Bearish Engulfing")
    elif pattern=="HAMMER": score+=2; reasons.append("Hammer -> CALL")
    total+=2
    sup,res=calc_support_resistance(candles)
    if price<=sup*1.001: score+=1; reasons.append("At Support -> CALL")
    elif price>=res*0.999: score-=1; reasons.append("At Resistance -> PUT")
    total+=1
    confidence=abs(score)/total*100 if total else 0
    direction="CALL 🟢" if score>0 else "PUT 🔴" if score<0 else "WAIT"
    if confidence>=70:
        return {"signal":direction,"confidence":round(confidence),"reasons":reasons}
    return {"signal":"WAIT ⏳","confidence":round(confidence),"reasons":reasons}
