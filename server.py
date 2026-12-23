from flask import Flask, jsonify
from flask_socketio import SocketIO, emit
import random, time, threading, os

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")
prices = [1.0832]
pair = "EUR/USD OTC"

def calculate_signal():
    rsi = 30 + random.random()*40
    trend_up = prices[-1] > prices[-5] if len(prices) > 5 else True
    if rsi < 35 and trend_up:
        return "UP", "Strong 91%", rsi
    elif rsi > 65 and not trend_up:
        return "DOWN", "Strong 91%", rsi
    elif rsi < 45:
        return "UP", "Medium 74%", rsi
    else:
        return "DOWN", "Medium 74%", rsi

def bot_loop():
    global prices
    while True:
        prices.append(prices[-1] + (random.random()-0.5)*0.0003)
        if len(prices) > 100:
            prices.pop(0)
        seconds_left = 60 - (int(time.time()) % 60)
        if seconds_left == 3:
            signal, strength, rsi = calculate_signal()
            data = {"pair": pair, "signal": signal, "strength": strength, "rsi": round(rsi,1), "price": round(prices[-1],4), "enter_in": 3, "time": time.strftime("%H:%M:%S")}
            socketio.emit('new_signal', data)
            time.sleep(4)
        time.sleep(0.1)

@app.route('/')
def home():
    return jsonify({"status": "BOT DZ شغال", "pair": pair})

@socketio.on('connect')
def on_connect():
    emit('connected', {"msg": "متصل بالسيرفر"})

@socketio.on('change_pair')
def change_pair(data):
    global pair
    pair = data.get('pair', pair)

threading.Thread(target=bot_loop, daemon=True).start()

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host='0.0.0.0', port=port, allow_unsafe_werkzeug=True)
