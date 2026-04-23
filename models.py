import random
import time
import logging
from pymongo import MongoClient


class MongoDBLogger:
    def __init__(self, db_name='restaurant_logs', host='localhost', port=27017):
        self.client = MongoClient(host, port)
        self.db = self.client[db_name]

    def log(self, collection_name, level, name, message, pathname, lineno, additional_data=None):
        log_entry = {
            'timestamp': time.time(),
            'level': level,
            'message': message,
            'system': name,
            'pathname': pathname,
            'lineno': lineno
        }

        if additional_data:
            log_entry.update(additional_data)

        collection = self.db[collection_name]
        collection.insert_one(log_entry)

    def get_temperature_stats(self):
        """Получить статистику по температуре"""
        collection = self.db['temperature_log']
        cursor = collection.find({})

        temps = []
        for record in cursor:
            temps.append(record['value'])

        if not temps:
            return None

        avg_temp = sum(temps) / len(temps)
        max_temp = max(temps)

        return {
            'average': round(avg_temp, 2),
            'maximum': round(max_temp, 2),
            'count': len(temps)
        }

    def get_humidity_stats(self):
        """Получить статистику по влажности"""
        collection = self.db['humidity_log']
        cursor = collection.find({})

        hums = []
        for record in cursor:
            hums.append(record['value'])

        if not hums:
            return None

        avg_hum = sum(hums) / len(hums)
        max_hum = max(hums)

        return {
            'average': round(avg_hum, 2),
            'maximum': round(max_hum, 2),
            'count': len(hums)
        }

    def get_feedback_stats(self):
        """Получить статистику по отзывам"""
        collection = self.db['feedback_log']
        cursor = collection.find({})

        if cursor.count() == 0:
            return None

        feedback_stats = {
            'excellent': 0,
            'good': 0,
            'average': 0,
            'poor': 0,
            'very_poor': 0,
            'total': 0
        }

        for record in cursor:
            if 'additional_data' in record and 'feedback' in record['additional_data']:
                feedback = record['additional_data']['feedback']
                for key in feedback_stats:
                    if key in feedback:
                        feedback_stats[key] += feedback[key]

        feedback_stats['total'] = sum(
            feedback_stats[k] for k in ['excellent', 'good', 'average', 'poor', 'very_poor']
        )

        return feedback_stats


class SmartRestaurantSystem:
    def __init__(self, name):
        self.name = name
        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(logging.INFO)
        self.mongo_logger = MongoDBLogger()

    def info(self, msg):
        self.logger.info(msg)
        frame = logging.currentframe()
        while frame and frame.f_code.co_filename == __file__:
            frame = frame.f_back
        pathname = frame.f_code.co_filename if frame else __file__
        lineno = frame.f_lineno if frame else 0
        self.mongo_logger.log('system_logs', 'INFO', self.name, msg, pathname, lineno)

    def run(self):
        self.info(f"{self.__class__.__name__} запущена")

    def connect(self):
        raise NotImplementedError

class CRMSystem(SmartRestaurantSystem):
    def __init__(self, name="CRM System"):
        super().__init__(name)


class POSSystem(SmartRestaurantSystem):
    def __init__(self, name="POS System"):
        super().__init__(name)

class SmartKitchenDisplay(SmartRestaurantSystem):
    def __init__(self, name="Smart Kitchen Display"):
        super().__init__(name)

class OnlineOrderSystem(SmartRestaurantSystem):
    def __init__(self, name="Online Order System"):
        super().__init__(name)

class Heater(SmartRestaurantSystem):
    def __init__(self, name="Heater"):
        super().__init__(name)
        self.is_on = False
        self.threshold = 20.0

    def auto_power(self, current_temp):
        if current_temp < self.threshold and not self.is_on:
            self.is_on = True
            self.info(f"Обогреватель включен (температура {current_temp} < {self.threshold})")
        elif current_temp >= self.threshold and self.is_on:
            self.is_on = False
            self.info(f"Обогреватель выключен (температура {current_temp} >= {self.threshold})")
        return self.is_on


class Humidifier(SmartRestaurantSystem):
    def __init__(self, name="Humidifier"):
        super().__init__(name)
        self.is_on = False
        self.threshold = 40.0

    def auto_power(self, current_humidity):
        if current_humidity < self.threshold and not self.is_on:
            self.is_on = True
            self.info(f"Увлажнитель включен (влажность {current_humidity} < {self.threshold})")
        elif current_humidity >= self.threshold and self.is_on:
            self.is_on = False
            self.info(f"Увлажнитель выключен (влажность {current_humidity} >= {self.threshold})")
        return self.is_on


class ClimatControl(SmartRestaurantSystem):
    def __init__(self, name="Climat Control"):
        super().__init__(name)
        self.temperature = 22.0
        self.humidity = 50.0
        self.heater = Heater()
        self.humidifier = Humidifier()

    def set_temperature(self, temp):
        self.temperature = float(temp)

    def set_humidity(self, humidity):
        self.humidity = float(humidity)

    def emulate(self):
        self.temperature += random.uniform(-0.5, 0.5)
        self.temperature = max(18.0, min(30.0, self.temperature))
        self.humidity += random.uniform(-2.0, 2.0)
        self.humidity = max(30.0, min(70.0, self.humidity))

    def log_temperature(self):
        additional_data = {
            'value': self.temperature,
            'unit': 'C',
            'heater_on': self.heater.is_on,
            'threshold': self.heater.threshold
        }
        self.mongo_logger.log('temperature_log', 'INFO', self.name,
                              f"Current temperature: {self.temperature}",
                              __file__, 0, additional_data)

    def log_humidity(self):
        additional_data = {
            'value': self.humidity,
            'unit': '%',
            'humidifier_on': self.humidifier.is_on,
            'threshold': self.humidifier.threshold
        }
        self.mongo_logger.log('humidity_log', 'INFO', self.name,
                              f"Current humidity: {self.humidity}",
                              __file__, 0, additional_data)

    def connect(self):
        self.emulate()
        heater_state = self.heater.auto_power(self.temperature)
        humidifier_state = self.humidifier.auto_power(self.humidity)

        self.log_temperature()
        self.log_humidity()

        temp_stats = self.mongo_logger.get_temperature_stats()
        hum_stats = self.mongo_logger.get_humidity_stats()

        return {
            "sensor": self.name,
            "temperature": round(self.temperature, 1),
            "humidity": round(self.humidity, 1),
            "heater_on": heater_state,
            "humidifier_on": humidifier_state,
            "heater_threshold": self.heater.threshold,
            "humidifier_threshold": self.humidifier.threshold,
            "temperature_stats": temp_stats,
            "humidity_stats": hum_stats,
            "timestamp": time.time()
        }


class CustomerFeedback(SmartRestaurantSystem):
    def __init__(self, name="Customer Feedback"):
        super().__init__(name)

    def generate_feedback(self):
        feedback = {
            "excellent": random.randint(50, 150),
            "good": random.randint(100, 200),
            "average": random.randint(150, 300),
            "poor": random.randint(20, 50),
            "very_poor": random.randint(5, 30)
        }
        return feedback

    def log_feedback(self):
        feedback = self.generate_feedback()
        additional_data = {
            'feedback': feedback  # Изменено с 'feedback_types' на 'feedback'
        }
        self.mongo_logger.log('feedback_log', 'INFO', self.name,
                            "New feedback generated",
                            __file__, 0, additional_data)
        return feedback


class AutomaticLightAdjustment(SmartRestaurantSystem):
    def __init__(self, name="Automatic Light Adjustment"):
        super().__init__(name)
        self.light_state = False

    def set_light(self, state):
        if isinstance(state, bool):
            self.light_state = state
        else:
            self.light_state = state.lower() == 'on'
        return self.light_state

    def connect(self):
        return {
            "light_state": self.light_state,
            "status": "on" if self.light_state else "off"
        }


class OrderReadinessDisplay(SmartRestaurantSystem):
    def __init__(self, name="Order Readiness Display"):
        super().__init__(name)
        self.orders = {}

    def set_order_status(self, order_id, status):
        self.orders[order_id] = status

    def generate_order_status(self):
        if not self.orders:
            order_count = random.randint(3, 5)
            for i in range(order_count):
                self.orders[i + 1] = random.choice(['Готов', 'В процессе', 'Не начат', 'Завершен'])
        return {'orders': [{'order_id': k, 'status': v} for k, v in self.orders.items()]}