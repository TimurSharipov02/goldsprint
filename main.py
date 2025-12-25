"""Точка входа в приложение Gold Sprint."""
import logging
import sys
from pathlib import Path

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('gold_sprint.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

def create_services():
    """
    Создает и настраивает все сервисы приложения.
    Этот код ВЫНЕСЕН из MainWindow для разделения ответственности.
    """
    try:
        logger.info("Создание сервисов приложения...")
        
        # 1. Менеджер состояния (сохранение/загрузка)
        from core.state_manager import StateManager
        state_manager = StateManager()
        logger.info("StateManager создан")
        
        # 2. Пытаемся загрузить сохраненное состояние
        saved_state = None
        save_files = state_manager.get_save_files()
        if save_files:
            latest_file = save_files[0]
            saved_state = state_manager.load_tournament(latest_file.name)
            if saved_state:
                logger.info(f"Загружено сохраненное состояние из {latest_file}")
        
        # 3. Турнир (с загруженным или новым состоянием)
        from core.tournament.tournament import Tournament
        tournament = Tournament(state=saved_state)
        logger.info("Tournament создан")
        
        # 4. Менеджер датчиков
        from core.sensor_manager import get_sensor_manager
        sensor_manager = get_sensor_manager()
        logger.info("SensorManager создан")
        
        # 5. Возвращаем словарь сервисов
        services = {
            'tournament': tournament,
            'state_manager': state_manager,
            'sensor_manager': sensor_manager,
        }
        
        logger.info("Все сервисы успешно созданы")
        return services
        
    except ImportError as e:
        logger.error(f"Ошибка импорта модулей: {e}")
        raise
    except Exception as e:
        logger.error(f"Ошибка создания сервисов: {e}")
        raise

def main():
    """Основная функция приложения."""
    try:
        logger.info("=" * 50)
        logger.info("Запуск Gold Sprint Race Manager")
        logger.info("=" * 50)
        
        # Проверяем зависимости GUI
        try:
            import customtkinter as ctk
            logger.info("CustomTkinter загружен успешно")
        except ImportError as e:
            logger.error(f"Ошибка импорта customtkinter: {e}")
            logger.error("Установите customtkinter: pip install customtkinter")
            input("Нажмите Enter для выхода...")
            return
        
        # Создаем сервисы
        services = create_services()
        
        # Запуск GUI с передачей готовых сервисов
        from gui.app import GoldSprintApp
        
        # Настройка темы CustomTkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Создаем приложение с ВСЕМИ сервисами
        app = GoldSprintApp(
            sensor_manager=services['sensor_manager'],
            tournament=services['tournament'],
            state_manager=services['state_manager']
        )
        
        app.mainloop()
        
        logger.info("Приложение завершено")
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()