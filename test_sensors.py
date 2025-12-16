#!/usr/bin/env python3
"""
Тестовый скрипт для проверки подключения к датчикам Magene S3+.
Обновлено для bleak >= 0.21.0
"""
import asyncio
import sys
import time
from bleak import BleakClient, BleakScanner
from bleak.exc import BleakError


# MAC-адреса датчиков
SENSOR_1_MAC = "B2E3C56C-E8EF-490C-6807-6031B7BC4D3C"
SENSOR_2_MAC = "DA7D92E7-C002-F034-3F15-158204C3EDFA"

# UUID характеристик CSC (Cycling Speed and Cadence)
CSC_SERVICE_UUID = "00001816-0000-1000-8000-00805f9b34fb"
CSC_MEASUREMENT_UUID = "00002a5b-0000-1000-8000-00805f9b34fb"


class SensorTester:
    """Тестер датчиков Magene S3+."""
    
    def __init__(self):
        self.connected = False
        self.data_count = 0
        self.wheel_revolutions = 0
        self.last_wheel_time = 0
        self.start_time = time.time()
    
    def parse_csc_data(self, data: bytearray):
        """Парсинг данных CSC (Cycling Speed and Cadence)."""
        # Флаги (1 байт)
        flags = data[0]
        wheel_rev_present = (flags & 0x01) != 0
        
        print(f"  Флаги: {flags:08b}")
        print(f"  Наличие данных об оборотах: {wheel_rev_present}")
        
        offset = 1
        wheel_revolutions = 0
        last_wheel_time = 0
        
        if wheel_rev_present and len(data) >= offset + 6:
            # Cumulative Wheel Revolutions (4 байта, uint32)
            wheel_revolutions = int.from_bytes(data[offset:offset+4], byteorder='little', signed=False)
            offset += 4
            
            # Last Wheel Event Time (2 байта, uint16)
            last_wheel_time = int.from_bytes(data[offset:offset+2], byteorder='little', signed=False)
            
            print(f"  Общие обороты: {wheel_revolutions}")
            print(f"  Время последнего оборота: {last_wheel_time} тиков (1/1024 сек)")
            
            # Вычисляем скорость если есть предыдущие данные
            if self.wheel_revolutions > 0:
                delta_revs = wheel_revolutions - self.wheel_revolutions
                delta_time_ticks = last_wheel_time - self.last_wheel_time
                
                if delta_time_ticks > 0:
                    delta_time_sec = delta_time_ticks / 1024.0
                    print(f"  Дельта оборотов: {delta_revs}")
                    print(f"  Дельта времени: {delta_time_sec:.3f} сек")
                    
                    if delta_time_sec > 0:
                        # Предположим длину окружности колеса 2.1 метра
                        wheel_circumference = 2.1
                        distance = delta_revs * wheel_circumference
                        speed_ms = distance / delta_time_sec
                        speed_kmh = speed_ms * 3.6
                        print(f"  Скорость: {speed_kmh:.2f} км/ч")
            
            self.wheel_revolutions = wheel_revolutions
            self.last_wheel_time = last_wheel_time
        
        self.data_count += 1
        print(f"  Получено пакетов данных: {self.data_count}")
        print("-" * 50)
    
    def notification_handler(self, sender: int, data: bytearray):
        """Обработчик уведомлений от BLE."""
        print(f"\nПолучены данные от характеристики {sender}:")
        print(f"  Длина данных: {len(data)} байт")
        print(f"  Данные (hex): {data.hex()}")
        
        try:
            self.parse_csc_data(data)
        except Exception as e:
            print(f"  Ошибка парсинга: {e}")
    
    async def test_connection(self, mac_address: str, name: str):
        """Тестирование подключения к датчику."""
        print(f"\n{'='*60}")
        print(f"Тестирование датчика: {name}")
        print(f"MAC-адрес: {mac_address}")
        print(f"{'='*60}")
        
        client = None
        try:
            # 1. Попытка подключения
            print("1. Подключение к датчику...")
            client = BleakClient(mac_address)
            await client.connect(timeout=10.0)
            print("   ✓ Успешно подключен")
            
            # 2. Получение списка сервисов (новый способ)
            print("\n2. Получение списка сервисов...")
            
            # В bleak >= 0.21.0 сервисы доступны через client.services
            # но это не коллекция с len(), нужно работать иначе
            services = client.services
            
            # Получаем список сервисов
            service_list = list(services)
            print(f"   Найдено сервисов: {len(service_list)}")
            
            # Выводим информацию о сервисах
            csc_service_found = False
            for i, service in enumerate(service_list):
                print(f"   Сервис {i+1}: {service.uuid}")
                if service.uuid.lower() == CSC_SERVICE_UUID.lower():
                    print("     ✓ Это CSC сервис!")
                    csc_service_found = True
                
                # Выводим характеристики
                for char in service.characteristics:
                    print(f"     Характеристика: {char.uuid}")
                    if char.uuid.lower() == CSC_MEASUREMENT_UUID.lower():
                        print("       ✓ Это характеристика измерений CSC!")
            
            # 3. Проверка CSC сервиса
            print("\n3. Проверка CSC сервиса...")
            if not csc_service_found:
                print("   ✗ CSC сервис не найден!")
                print("   Доступные сервисы:")
                for service in service_list:
                    print(f"     - {service.uuid}")
                return False
            
            print("   ✓ CSC сервис найден")
            
            # 4. Поиск характеристики измерений
            print("\n4. Поиск характеристики измерений CSC...")
            csc_measurement_char = None
            
            # Проходим по всем сервисам
            for service in service_list:
                if service.uuid.lower() == CSC_SERVICE_UUID.lower():
                    for char in service.characteristics:
                        if char.uuid.lower() == CSC_MEASUREMENT_UUID.lower():
                            csc_measurement_char = char
                            break
                    if csc_measurement_char:
                        break
            
            if not csc_measurement_char:
                print("   ✗ Характеристика измерений CSC не найдена!")
                return False
            
            print("   ✓ Характеристика измерений CSC найдена")
            
            # 5. Чтение текущего значения
            print("\n5. Чтение текущего значения...")
            try:
                value = await client.read_gatt_char(csc_measurement_char.uuid)
                print(f"   Текущее значение: {value.hex()}")
                if len(value) > 0:
                    self.parse_csc_data(value)
            except Exception as e:
                print(f"   Не удалось прочитать: {e}")
            
            # 6. Включение уведомлений
            print("\n6. Включение уведомлений...")
            await client.start_notify(csc_measurement_char.uuid, self.notification_handler)
            print("   ✓ Уведомления включены")
            print("   Крутите колесо велосипеда для получения данных...")
            print("   Нажмите Ctrl+C для остановки")
            
            # Ждем данные
            self.start_time = time.time()
            self.data_count = 0
            
            try:
                while True:
                    await asyncio.sleep(1)
                    elapsed = time.time() - self.start_time
                    print(f"\rВремя тестирования: {elapsed:.1f} сек | Пакетов: {self.data_count}", end="")
            except KeyboardInterrupt:
                print("\n\nОстановка тестирования...")
            
            # 7. Выключение уведомлений
            print("\n7. Выключение уведомлений...")
            await client.stop_notify(csc_measurement_char.uuid)
            print("   ✓ Уведомления выключены")
            
            return True
            
        except asyncio.TimeoutError:
            print("   ✗ Таймаут подключения (10 сек)")
            return False
        except BleakError as e:
            print(f"   ✗ Ошибка BLE: {e}")
            return False
        except Exception as e:
            print(f"   ✗ Неизвестная ошибка: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            if client:
                print("\n8. Отключение...")
                try:
                    await client.disconnect()
                    print("   ✓ Успешно отключен")
                except Exception as e:
                    print(f"   ✗ Ошибка отключения: {e}")
    
    async def scan_devices(self):
        """Сканирование BLE устройств."""
        print(f"\n{'='*60}")
        print("Сканирование BLE устройств...")
        print(f"{'='*60}")
        
        try:
            scanner = BleakScanner()
            devices = await scanner.discover(timeout=10.0)
            
            print(f"Найдено устройств: {len(devices)}\n")
            
            for i, device in enumerate(devices):
                print(f"Устройство {i+1}:")
                print(f"  Имя: {device.name or 'Unknown'}")
                print(f"  Адрес: {device.address}")
                
                # В новых версиях bleak rssi может быть в metadata
                if hasattr(device, 'rssi'):
                    print(f"  RSSI: {device.rssi} dBm")
                elif hasattr(device, 'metadata'):
                    metadata = device.metadata
                    if 'rssi' in metadata:
                        print(f"  RSSI: {metadata['rssi']} dBm")
                
                # Проверяем, похоже ли на Magene S3+
                device_name = device.name or ""
                if "Magene" in device_name or "S3+" in device_name:
                    print("  ✓ Похоже на датчик Magene S3+")
                elif mac_looks_like_sensor(device.address):
                    print("  ✓ MAC-адрес похож на датчик Magene")
                
                print("-" * 40)
            
            return devices
            
        except Exception as e:
            print(f"Ошибка сканирования: {e}")
            import traceback
            traceback.print_exc()
            return []


def mac_looks_like_sensor(mac: str) -> bool:
    """Проверяет, похож ли MAC-адрес на датчик Magene."""
    # Magene часто использует определенные префиксы
    mac_lower = mac.lower()
    # Проверяем наличие типичных для BLE датчиков паттернов
    if mac_lower.startswith(("b2:e3", "da:7d", "c8:fd", "f8:8e")):
        return True
    return False


async def main():
    """Основная функция."""
    print("=" * 60)
    print("ТЕСТЕР ДАТЧИКОВ MAGENE S3+")
    print("Версия для bleak >= 0.21.0")
    print("=" * 60)
    
    # Проверяем версию bleak
    try:
        import bleak
        print(f"Версия bleak: {bleak.__version__}")
    except:
        print("Версия bleak: неизвестна")
    
    tester = SensorTester()
    
    while True:
        print("\nВыберите действие:")
        print("1. Сканировать BLE устройства")
        print("2. Тестировать Датчик 1 (левый)")
        print("3. Тестировать Датчик 2 (правый)")
        print("4. Тестировать оба датчика")
        print("5. Выход")
        
        choice = input("Введите номер: ").strip()
        
        if choice == "1":
            await tester.scan_devices()
        
        elif choice == "2":
            await tester.test_connection(SENSOR_1_MAC, "Датчик 1 (левый)")
        
        elif choice == "3":
            await tester.test_connection(SENSOR_2_MAC, "Датчик 2 (правый)")
        
        elif choice == "4":
            # Тестируем оба датчика последовательно
            success1 = await tester.test_connection(SENSOR_1_MAC, "Датчик 1 (левый)")
            if success1:
                input("\nНажмите Enter для тестирования второго датчика...")
                await tester.test_connection(SENSOR_2_MAC, "Датчик 2 (правый)")
        
        elif choice == "5":
            print("\nВыход...")
            break
        
        else:
            print("Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nПрограмма завершена пользователем.")
    except Exception as e:
        print(f"\nКритическая ошибка: {e}")
        import traceback
        traceback.print_exc()