"""
Менеджер датчиков Magene S3+ для Gold Sprint.
Работает только с реальными датчиками Magene S3+ по BLE.
Обновлено для bleak >= 0.21.0
"""
import asyncio
import threading
import time
import logging
from typing import Optional, Dict, Callable, Any
from dataclasses import dataclass
from enum import Enum

# Проверяем наличие bleak
try:
    from bleak import BleakClient, BleakScanner
    from bleak.exc import BleakError
    BLEAK_AVAILABLE = True
except ImportError:
    BLEAK_AVAILABLE = False
    logging.warning("Bleak не установлен. Установите: pip install bleak>=0.21.0")

logger = logging.getLogger(__name__)


class SensorStatus(Enum):
    """Статус датчика."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


@dataclass
class SensorData:
    """Данные с датчика."""
    sensor_id: str
    wheel_revolutions: int = 0  # Суммарное количество оборотов
    last_wheel_time: int = 0    # Время последнего оборота (тики 1/1024 сек)
    speed_kmh: float = 0.0      # Текущая скорость (км/ч)
    distance_m: float = 0.0     # Пройденная дистанция (м)
    cumulative_distance_m: float = 0.0  # Общая дистанция с момента старта
    timestamp: float = 0.0      # Время получения данных


class MageneSensor:
    """Реальный датчик Magene S3+ по BLE."""
    
    # UUID характеристик CSC (Cycling Speed and Cadence)
    CSC_SERVICE_UUID = "00001816-0000-1000-8000-00805f9b34fb"
    CSC_MEASUREMENT_UUID = "00002a5b-0000-1000-8000-00805f9b34fb"
    
    def __init__(self, sensor_id: str, name: str, mac_address: str, 
                 wheel_circumference_m: float = 2.1):
        self.sensor_id = sensor_id
        self.name = name
        self.mac_address = mac_address
        self.wheel_circumference_m = wheel_circumference_m
        self.status = SensorStatus.DISCONNECTED
        self.data = SensorData(sensor_id=sensor_id)
        self._callbacks = []
        self._base_revolutions = 0  # Базовое значение оборотов на старте заезда
        self._base_distance = 0.0   # Базовое значение дистанции на старте заезда
        self._client: Optional[BleakClient] = None
        self._notification_enabled = False
        
        # Для сглаживания скорости
        self._speed_buffer = []  # Буфер для усреднения скорости
        self._max_buffer_size = 5
        self._last_movement_time = 0  # Время последнего движения
        
        if not BLEAK_AVAILABLE:
            logger.error(f"Bleak не доступен для датчика {name}")
            self.status = SensorStatus.ERROR
        
        logger.info(f"Инициализирован датчик: {name} (ID: {sensor_id}, MAC: {mac_address})")
    
    def add_callback(self, callback: Callable[[SensorData], None]):
        """Добавить callback для обновления данных."""
        self._callbacks.append(callback)
    
    def remove_callback(self, callback: Callable[[SensorData], None]):
        """Удалить callback."""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
    
    def _notify_callbacks(self):
        """Уведомить все callback'и об обновления данных."""
        for callback in self._callbacks:
            try:
                callback(self.data)
            except Exception as e:
                logger.error(f"Ошибка в callback датчика {self.name}: {e}")
    
    def reset_race_data(self):
        """Сброс данных для нового заезда."""
        self._base_revolutions = self.data.wheel_revolutions
        self._base_distance = self.data.cumulative_distance_m
        self._speed_buffer = []  # Очищаем буфер скорости
        self._last_movement_time = time.time()  # Сбрасываем время движения
        logger.debug(f"Сброшены базовые значения для датчика {self.name}")
    
    def get_race_distance(self) -> float:
        """Получить дистанцию, пройденную с начала текущего заезда."""
        current_total = self.data.cumulative_distance_m
        return max(0.0, current_total - self._base_distance)
    
    def update_from_revolutions(self, total_revolutions: int, last_wheel_time: int):
        """Обновить данные на основе оборотов колеса."""
        current_time = time.time()
        
        # Вычисляем дельту оборотов с последнего обновления
        if self.data.wheel_revolutions > 0:
            delta_revs = total_revolutions - self.data.wheel_revolutions
            delta_time_ticks = last_wheel_time - self.data.last_wheel_time
            
            if delta_time_ticks > 0 and delta_revs > 0:
                # Время в секундах (тики / 1024)
                delta_time_sec = delta_time_ticks / 1024.0
                
                # Дистанция за этот промежуток
                delta_distance = delta_revs * self.wheel_circumference_m
                
                # Скорость (м/с -> км/ч) - РЕАЛЬНАЯ БЕЗ ЗАДЕРЖЕК
                if delta_time_sec > 0:
                    speed_ms = delta_distance / delta_time_sec
                    self.data.speed_kmh = speed_ms * 3.6
                    
                    # Обновляем время последнего движения
                    self._last_movement_time = current_time
                else:
                    self.data.speed_kmh = 0.0
            else:
                # Если нет движения - быстро сбрасываем скорость
                time_since_last_movement = current_time - self._last_movement_time
                if time_since_last_movement > 0.5:  # Всего 0.5 секунды без движения
                    self.data.speed_kmh = 0.0
        else:
            # Первое измерение
            self.data.speed_kmh = 0.0
            self._last_movement_time = current_time
        
        # Обновляем общие значения
        self.data.wheel_revolutions = total_revolutions
        self.data.last_wheel_time = last_wheel_time
        self.data.cumulative_distance_m = total_revolutions * self.wheel_circumference_m
        self.data.distance_m = self.get_race_distance()
        self.data.timestamp = current_time
        
        self._notify_callbacks()
          
    def _parse_csc_data(self, data: bytearray):
        """Парсинг данных CSC (Cycling Speed and Cadence)."""
        # Флаги (1 байт)
        flags = data[0]
        wheel_rev_present = (flags & 0x01) != 0
        
        offset = 1
        wheel_revolutions = 0
        last_wheel_time = 0
        
        if wheel_rev_present and len(data) >= offset + 6:
            # Cumulative Wheel Revolutions (4 байта, uint32)
            wheel_revolutions = int.from_bytes(data[offset:offset+4], byteorder='little', signed=False)
            offset += 4
            
            # Last Wheel Event Time (2 байта, uint16)
            last_wheel_time = int.from_bytes(data[offset:offset+2], byteorder='little', signed=False)
            
            # Обновляем данные
            self.update_from_revolutions(wheel_revolutions, last_wheel_time)
    
    def _notification_handler(self, sender: int, data: bytearray):
        """Обработчик уведомлений от BLE."""
        try:
            self._parse_csc_data(data)
            if self.status != SensorStatus.CONNECTED:
                self.status = SensorStatus.CONNECTED
                logger.info(f"Датчик {self.name} подключен и передает данные")
        except Exception as e:
            logger.error(f"Ошибка обработки данных от датчика {self.name}: {e}")
            self.status = SensorStatus.ERROR
    
    async def connect(self):
        """Подключиться к датчику по BLE."""
        if not BLEAK_AVAILABLE:
            logger.error(f"Нельзя подключиться к {self.name}: Bleak недоступен")
            self.status = SensorStatus.ERROR
            return False
        
        if self.status == SensorStatus.CONNECTED and self._client and self._client.is_connected:
            logger.warning(f"Датчик {self.name} уже подключен")
            return True
        
        self.status = SensorStatus.CONNECTING
        logger.info(f"Подключение к датчику {self.name} ({self.mac_address})...")
        
        try:
            self._client = BleakClient(self.mac_address)
            await self._client.connect(timeout=10.0)
            
            # Проверяем наличие CSC сервиса
            csc_service_found = False
            
            # Получаем список сервисов
            services = list(self._client.services)
            logger.debug(f"Найдено сервисов на датчике {self.name}: {len(services)}")
            
            for service in services:
                logger.debug(f"Сервис: {service.uuid}")
                if service.uuid.lower() == self.CSC_SERVICE_UUID.lower():
                    csc_service_found = True
                    logger.info(f"Найден CSC сервис на датчике {self.name}")
                    break
            
            if not csc_service_found:
                logger.error(f"Датчик {self.name} не поддерживает CSC сервис")
                logger.error("Доступные сервисы:")
                for service in services:
                    logger.error(f"  - {service.uuid}")
                await self.disconnect()
                return False
            
            await self.start_notifications()
            self.status = SensorStatus.CONNECTED
            logger.info(f"Датчик {self.name} успешно подключен")
            return True
            
        except asyncio.TimeoutError:
            logger.error(f"Таймаут подключения к датчику {self.name}")
            self.status = SensorStatus.ERROR
            return False
        except BleakError as e:
            logger.error(f"Ошибка BLE при подключении к {self.name}: {e}")
            self.status = SensorStatus.ERROR
            return False
        except Exception as e:
            logger.error(f"Неизвестная ошибка при подключении к {self.name}: {e}")
            import traceback
            logger.error(traceback.format_exc())
            self.status = SensorStatus.ERROR
            return False
    
    async def disconnect(self):
        """Отключиться от датчика."""
        if self._client:
            try:
                if self._client.is_connected:
                    await self.stop_notifications()
                    await self._client.disconnect()
            except Exception as e:
                logger.error(f"Ошибка при отключении датчика {self.name}: {e}")
            finally:
                self._client = None
        
        self.status = SensorStatus.DISCONNECTED
        logger.info(f"Датчик {self.name} отключен")
    
    async def start_notifications(self):
        """Включить уведомления от датчика."""
        if not self._client:
            logger.warning(f"Нельзя включить уведомления: датчик {self.name} не инициализирован")
            return
        
        try:
            if not self._client.is_connected:
                logger.warning(f"Нельзя включить уведомления: датчик {self.name} не подключен")
                return
            
            # Ищем характеристику CSC Measurement
            csc_char_found = False
            for service in self._client.services:
                if service.uuid.lower() == self.CSC_SERVICE_UUID.lower():
                    for char in service.characteristics:
                        if char.uuid.lower() == self.CSC_MEASUREMENT_UUID.lower():
                            await self._client.start_notify(char.uuid, self._notification_handler)
                            csc_char_found = True
                            break
                    if csc_char_found:
                        break
            
            if not csc_char_found:
                logger.error(f"Не найдена характеристика CSC Measurement на датчике {self.name}")
                return
            
            self._notification_enabled = True
            logger.debug(f"Уведомления для датчика {self.name} включены")
            
        except Exception as e:
            logger.error(f"Ошибка включения уведомлений для {self.name}: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
    
    async def stop_notifications(self):
        """Выключить уведомления от датчика."""
        if not self._client or not self._notification_enabled:
            return
        
        try:
            if not self._client.is_connected:
                return
            
            # Ищем характеристику CSC Measurement
            for service in self._client.services:
                if service.uuid.lower() == self.CSC_SERVICE_UUID.lower():
                    for char in service.characteristics:
                        if char.uuid.lower() == self.CSC_MEASUREMENT_UUID.lower():
                            await self._client.stop_notify(char.uuid)
                            self._notification_enabled = False
                            logger.debug(f"Уведомления для датчика {self.name} выключены")
                            return
            
        except Exception as e:
            logger.error(f"Ошибка выключения уведомлений для {self.name}: {e}")


class SensorManager:
    """Менеджер для работы с несколькими датчиками."""
    
    def __init__(self):
        self.sensors: Dict[str, MageneSensor] = {}
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        
        logger.info("Менеджер датчиков инициализирован")
    
    def _run_loop(self):
        """Запуск asyncio loop в отдельном потоке."""
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()
    
    def _run_async(self, coro):
        """Запуск асинхронной функции из синхронного кода."""
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        try:
            return future.result(timeout=15)
        except Exception as e:
            logger.error(f"Ошибка выполнения асинхронной операции: {e}")
            raise
    
    def register_sensor(self, sensor: MageneSensor):
        """Зарегистрировать датчик в менеджере."""
        self.sensors[sensor.sensor_id] = sensor
        logger.info(f"Датчик {sensor.name} зарегистрирован в менеджере")
    
    def get_sensor(self, sensor_id: str) -> Optional[MageneSensor]:
        """Получить датчик по ID."""
        return self.sensors.get(sensor_id)
    
    def get_all_sensors(self) -> list[MageneSensor]:
        """Получить все датчики."""
        return list(self.sensors.values())
    
    def connect_sensor(self, sensor_id: str) -> bool:
        """Подключиться к датчику."""
        sensor = self.get_sensor(sensor_id)
        if not sensor:
            logger.error(f"Датчик {sensor_id} не найден")
            return False
        
        try:
            return self._run_async(sensor.connect())
        except Exception as e:
            logger.error(f"Ошибка подключения к датчику {sensor_id}: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def disconnect_sensor(self, sensor_id: str) -> bool:
        """Отключиться от датчика."""
        sensor = self.get_sensor(sensor_id)
        if not sensor:
            return False
        
        try:
            self._run_async(sensor.disconnect())
            return True
        except Exception as e:
            logger.error(f"Ошибка отключения от датчика {sensor_id}: {e}")
            return False
    
    def connect_all_sensors(self):
        """Подключиться ко всем датчиками."""
        results = {}
        for sensor_id, sensor in self.sensors.items():
            results[sensor_id] = self.connect_sensor(sensor_id)
        return results
    
    def disconnect_all_sensors(self):
        """Отключиться от всех датчиков."""
        for sensor_id, sensor in self.sensors.items():
            self.disconnect_sensor(sensor_id)
    
    def reset_all_race_data(self):
        """Сбросить данные заезда для всех датчиков."""
        for sensor in self.sensors.values():
            sensor.reset_race_data()
        logger.info("Данные заезда сброшены для всех датчиков")
    
    def create_default_sensors(self):
        """Создать датчики по умолчанию из конфига."""
        from config import SENSORS_CONFIG
        
        for sensor_key, config in SENSORS_CONFIG.items():
            sensor = MageneSensor(
                sensor_id=sensor_key,
                name=config["name"],
                mac_address=config["mac_address"],
                wheel_circumference_m=config.get("wheel_circumference_m", 2.1)
            )
            
            self.register_sensor(sensor)
    
    def get_sensor_status_summary(self) -> Dict[str, Dict]:
        """Получить сводку статусов всех датчиков."""
        summary = {}
        for sensor_id, sensor in self.sensors.items():
            summary[sensor_id] = {
                "name": sensor.name,
                "mac": sensor.mac_address,
                "status": sensor.status.value,
                "speed_kmh": sensor.data.speed_kmh,
                "distance_m": sensor.data.distance_m,
                "race_distance_m": sensor.get_race_distance(),
                "connected": sensor.status == SensorStatus.CONNECTED
            }
        return summary


# Синглтон менеджера датчиков
_sensor_manager_instance = None

def get_sensor_manager() -> SensorManager:
    """Получить экземпляр менеджера датчиков (синглтон)."""
    global _sensor_manager_instance
    if _sensor_manager_instance is None:
        _sensor_manager_instance = SensorManager()
        _sensor_manager_instance.create_default_sensors()
    return _sensor_manager_instance