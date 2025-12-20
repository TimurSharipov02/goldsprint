"""
Конфигурация приложения Gold Sprint.
"""

# Настройки датчиков Magene S3+
SENSORS_CONFIG = {
    "sensor_1": {
        "name": "Датчик 1 (Левый)",
        "mac_address": "B2E3C56C-E8EF-490C-6807-6031B7BC4D3C",
        "wheel_circumference_m": 2.1,  # Длина окружности колеса в метрах
        "track": "left"  # Левая дорожка
    },
    "sensor_2": {
        "name": "Датчик 2 (Правый)",
        "mac_address": "DA7D92E7-C002-F034-3F15-158204C3EDFA",
        "wheel_circumference_m": 2.1,
        "track": "right"  # Правая дорожка
    }
}

# Настройки заезда
RACE_CONFIG = {
    "default_duration_sec": 20,
    "countdown_sec": 3,
    "min_participants": 2,
    "max_participants": 32,
    "max_connection_attempts": 3,
    "connection_timeout_sec": 10
}

# Настройки GUI
GUI_CONFIG = {
    "window_title": "Gold Sprint Race Manager",
    "window_size": "1200x800",
    "theme": "clam",
    "update_interval_ms": 100
}

# Настройки Bluetooth
BLUETOOTH_CONFIG = {
    "scan_timeout_sec": 5,
    "connection_timeout_sec": 10,
    "retry_attempts": 3
}

# Настройки логирования
LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "date_format": "%Y-%m-%d %H:%M:%S"
}