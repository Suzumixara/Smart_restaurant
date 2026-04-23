from flask import Flask, jsonify, render_template, request
import time
import logging
from models import (
    CRMSystem, POSSystem, SmartKitchenDisplay, MongoDBLogger, OnlineOrderSystem,
    ClimatControl, CustomerFeedback, AutomaticLightAdjustment,
    OrderReadinessDisplay
)

app = Flask(__name__)

try:
    crm = CRMSystem()
    pos = POSSystem()
    kitchen_display = SmartKitchenDisplay()
    climat_control = ClimatControl()
    online_order = OnlineOrderSystem()
    light_adjustment = AutomaticLightAdjustment()
    order_display = OrderReadinessDisplay()
    customer_feedback = CustomerFeedback()
    mongo_logger = MongoDBLogger()
except Exception as e:
    print(f"Initialization error: {e}")
    raise

@app.before_request
def log_request():
    frame = logging.currentframe()
    while frame and frame.f_code.co_filename == __file__:
        frame = frame.f_back
    pathname = frame.f_code.co_filename if frame else __file__
    lineno = frame.f_lineno if frame else 0

    mongo_logger.log('request_logs', 'INFO', 'app',
                    f"Запрос: {request.method} {request.path}",
                    pathname, lineno)

@app.route('/')
def home():
    mongo_logger.log('page_views', 'INFO', 'app',
                    "Главная страница запрошена",
                    __file__, 0)
    return render_template('../FlaskProject2/templates/index.html')

# Остальные маршруты остаются без изменений
@app.route('/crm')
def crm_system():
    crm.run()
    return "CRM System Activated"

@app.route('/pos')
def pos_system():
    pos.run()
    return "POS System Activated"

@app.route('/kitchen_display')
def kitchen_display_system():
    kitchen_display.run()
    return "Smart Kitchen Display Activated"

@app.route('/climat_control')
def climat_control_system():
    climat_control.run()
    return "Climat Control System Activated"

@app.route('/online_order')
def online_order_system():
    online_order.run()
    return "Online Order System Activated"

@app.route('/connect/light')
def connect_light():
    return jsonify({
        "light_state": light_adjustment.light_state,
        "timestamp": time.time()
    })

@app.route('/order_display')
def order_display_system():
    order_display.run()
    return "Order Readiness Display Activated"

@app.route('/connect/climat')
def connect_climat():
    return jsonify(climat_control.connect())

@app.route('/connect/feedback')
def connect_feedback():
    feedback = customer_feedback.log_feedback()  # Используем log_feedback вместо generate_feedback
    return jsonify(feedback)

@app.route('/connect/order')
def connect_order():
    return jsonify(order_display.generate_order_status())

@app.route('/command', methods=['POST'])
def handle_command():
    command_data = request.get_json()
    command = command_data.get('command', '').lower().split()
    response = {'status': 'Команда не распознана'}

    if len(command) > 0:
        if command[0] == 'set_temp' and len(command) > 1:
            try:
                temp = float(command[1])
                if 18 <= temp <= 30:
                    climat_control.set_temperature(temp)
                    response['status'] = f'Температура установлена на {temp}°C'
                else:
                    response['status'] = 'Температура должна быть от 18 до 30°C'
            except ValueError:
                response['status'] = 'Неверное значение температуры'

        elif command[0] == 'set_humidity' and len(command) > 1:
            try:
                humidity = float(command[1])
                if 30 <= humidity <= 70:
                    climat_control.set_humidity(humidity)
                    response['status'] = f'Влажность установлена на {humidity}%'
                else:
                    response['status'] = 'Влажность должна быть от 30 до 70%'
            except ValueError:
                response['status'] = 'Неверное значение влажности'

        elif command[0] == 'order_ready' and len(command) > 1:
            try:
                order_id = int(command[1])
                order_display.set_order_status(order_id, 'Готов')
                response['status'] = f'Заказ #{order_id} помечен как "Готов"'
            except ValueError:
                response['status'] = 'Неверный номер заказа'

        elif command[0] == 'order_in_progress' and len(command) > 1:
            try:
                order_id = int(command[1])
                order_display.set_order_status(order_id, 'В процессе')
                response['status'] = f'Заказ #{order_id} помечен как "В процессе"'
            except ValueError:
                response['status'] = 'Неверный номер заказа'

        elif command[0] == 'light' and len(command) > 1:
            state = command[1]
            if state in ['on', 'off']:
                light_adjustment.set_light(state == 'on')
                response['status'] = f'Свет {"включен" if state == "on" else "выключен"}'
            else:
                response['status'] = 'Используйте "light on" или "light off"'

        elif command[0] == 'heater' and len(command) > 1:
            state = command[1]
            if state in ['on', 'off']:
                climat_control.heater.is_on = (state == 'on')
                response['status'] = f'Обогреватель {"включен" if state == "on" else "выключен"}'
            else:
                response['status'] = 'Используйте "heater on" или "heater off"'

        elif command[0] == 'humidifier' and len(command) > 1:
            state = command[1]
            if state in ['on', 'off']:
                climat_control.humidifier.is_on = (state == 'on')
                response['status'] = f'Увлажнитель {"включен" if state == "on" else "выключен"}'
            else:
                response['status'] = 'Используйте "humidifier on" или "humidifier off"'

    return jsonify(response)

@app.route('/set_heater_threshold/<float:threshold>')
def set_heater_threshold(threshold):
    climat_control.heater.threshold = threshold
    return jsonify({
        "status": f"Порог обогревателя установлен на {threshold}°C",
        "threshold": threshold
    })

@app.route('/set_humidifier_threshold/<float:threshold>')
def set_humidifier_threshold(threshold):
    climat_control.humidifier.threshold = threshold
    return jsonify({
        "status": f"Порог увлажнителя установлен на {threshold}%",
        "threshold": threshold
    })

@app.route('/get_heater_status')
def get_heater_status():
    return jsonify({
        "is_on": climat_control.heater.is_on,
        "threshold": climat_control.heater.threshold,
        "timestamp": time.time()
    })

@app.route('/get_humidifier_status')
def get_humidifier_status():
    return jsonify({
        "is_on": climat_control.humidifier.is_on,
        "threshold": climat_control.humidifier.threshold,
        "timestamp": time.time()
    })

@app.route('/stats/temperature')
def get_temperature_stats():
    stats = mongo_logger.get_temperature_stats()
    return jsonify(stats if stats else {"error": "No temperature data available"})

@app.route('/stats/humidity')
def get_humidity_stats():
    stats = mongo_logger.get_humidity_stats()
    return jsonify(stats if stats else {"error": "No humidity data available"})

@app.route('/stats/feedback')
def get_feedback_stats():
    stats = mongo_logger.get_feedback_stats()
    return jsonify(stats if stats else {"error": "No feedback data available"})


if __name__ == '__main__':
    app.run(debug=True)