# BOT TRIDE PRO HK² - V2 AI ENGINE
# Powered by GPT-6 Astra + All Indicators

PAIRS = {
    "CURRENCIES_OTC": [
        "EUR/USD OTC", "EUR/RUB OTC", "NGN/USD OTC", "SAR/CNY OTC",
        "UAH/USD OTC", "USD/ARS OTC", "USD/CHF OTC", "USD/COP OTC",
        "USD/THB OTC", "CHF/NOK OTC", "EUR/HUF OTC", "USD/BDT OTC",
        "USD/CLP OTC", "KES/USD OTC", "YER/USD OTC", "USD/CNH OTC",
        "ZAR/USD OTC", "CAD/JPY OTC", "AED/CNY OTC", "USD/EGP OTC",
        "USD/DZD OTC", "USD/MXN OTC", "AUD/CAD OTC", "BHD/CNY OTC",
        "CHF/JPY OTC", "EUR/TRY OTC", "OMR/CNY OTC", "TND/USD OTC",
        "USD/SGD OTC", "USD/RUB OTC", "CAD/CHF OTC", "USD/JPY OTC",
        "USD/BRL OTC", "EUR/JPY OTC", "LBP/USD OTC", "USD/IDR OTC",
        "USD/MYR OTC", "USD/PKR OTC", "AUD/CHF OTC", "AUD/JPY OTC",
        "MAD/USD OTC", "USD/INR OTC", "EUR/CHF OTC", "USD/CAD OTC",
        "QAR/CNY OTC", "USD/VND OTC"
    ],
    "CURRENCIES": [
        "EUR/USD", "AUD/USD", "EUR/AUD", "EUR/CAD", "EUR/JPY",
        "AUD/CAD", "AUD/CHF", "AUD/JPY", "CAD/CHF", "CAD/JPY",
        "EUR/CHF", "USD/CAD", "USD/CHF", "CHF/JPY", "USD/JPY", "GBP/USD"
    ],
    "COMMODITIES": [
        "Gold OTC", "Silver OTC", "Brent Oil OTC", "WTI Crude Oil OTC",
        "Platinum spot OTC", "Palladium spot OTC",
        "Gold", "Silver", "Brent Oil", "WTI Crude Oil", "Natural Gas"
    ],
    "STOCKS": [
        "Apple OTC", "Amazon OTC", "Tesla OTC", "Boeing OTC",
        "Pfizer OTC", "Intel OTC", "Alibaba OTC", "Coinbase OTC",
        "AMD OTC", "VISA OTC", "McDonald's OTC", "FedEx OTC",
        "Apple", "Tesla", "Boeing", "Pfizer", "Alibaba", "Intel", "AMD"
    ],
    "INDICES": [
        "SP500 OTC", "US100 OTC", "DJI30 OTC", "D30EUR OTC",
        "JPN225 OTC", "AUS 200 OTC", "100GBP OTC", "E35EUR OTC",
        "E50EUR OTC", "F40EUR OTC",
        "SP500", "US100", "DJI30", "JPN225", "AUS 200", "CAC 40"
    ]
}

# AI ENGINE - ALL INDICATORS
def ai_analyze(candles):
    score = 0
    total = 0
    reasons = []

    # 1. RSI
    rsi = calc_rsi(candles)
    if rsi < 30: score += 2; reasons.append("RSI oversold -> CALL")
    elif rsi > 70: score -= 2; reasons.append("RSI overbought -> PUT")
    total += 2

    # 2. MACD
    macd, signal = calc_macd(candles)
    if macd > signal: score += 2; reasons.append("MACD bullish")
    else: score -= 2; reasons.append("MACD bearish")
    total += 2

    # 3. Bollinger Bands
    upper, lower, price = calc_bollinger(candles)
    if price <= lower: score += 2; reasons.append("Price at lower Bollinger -> CALL")
    elif price >= upper: score -= 2; reasons.append("Price at upper Bollinger -> PUT")
    total += 2

    # 4. EMA Trend
    ema9, ema21, ema50 = calc_ema(candles)
    if ema9 > ema21 > ema50: score += 2; reasons.append("EMA trend UP")
    elif ema9 < ema21 < ema50: score -= 2; reasons.append("EMA trend DOWN")
    total += 2

    # 5. Stochastic
    stoch = calc_stochastic(candles)
    if stoch < 20: score += 1; reasons.append("Stochastic oversold")
    elif stoch > 80: score -= 1; reasons.append("Stochastic overbought")
    total += 1

    # 6. ADX - قوة الترند
    adx = calc_adx(candles)
    if adx > 25: score += 1; reasons.append(f"Strong trend ADX {adx}")
    total += 1

    # 7. Candlestick Pattern
    pattern = detect_pattern(candles)
    if pattern == "HAMMER": score += 2; reasons.append("Hammer -> CALL")
    elif pattern == "SHOOTING_STAR": score -= 2; reasons.append("Shooting Star -> PUT")
    elif pattern == "ENGULFING_BULL": score += 2; reasons.append("Bullish Engulfing")
    elif pattern == "ENGULFING_BEAR": score -= 2; reasons.append("Bearish Engulfing")
    total += 2

    # 8. Support / Resistance
    sup, res = calc_support_resistance(candles)
    if price <= sup: score += 1; reasons.append("At Support -> CALL")
    elif price >= res: score -= 1; reasons.append("At Resistance -> PUT")
    total += 1

    # النتيجة النهائية
    confidence = abs(score) / total * 100
    direction = "CALL 🟢" if score > 0 else "PUT 🔴" if score < 0 else "WAIT"

    # نبعث غير إذا الثقة فوق 70%
    if confidence >= 70:
        return {"signal": direction, "confidence": round(confidence), "reasons": reasons}
    else:
        return {"signal": "WAIT ⏳", "confidence": round(confidence), "reasons": reasons}
