"""
Точка входа в приложение Gold Sprint.
"""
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

def main():
    """Основная функция приложения."""
    try:
        logger.info("=" * 50)
        logger.info("Запуск Gold Sprint Race Manager")
        logger.info("=" * 50)
        
        # Проверяем зависимости
        try:
            import tkinter as tk
            from core.tournament import Tournament
            from core.state_manager import StateManager
            logger.info("Все зависимости загружены успешно")
        except ImportError as e:
            logger.error(f"Ошибка импорта: {e}")
            logger.error("Установите необходимые зависимости: pip install bleak")
            input("Нажмите Enter для выхода...")
            return
        
        # Запуск GUI
        from gui.main_window import MainWindow
        
        root = tk.Tk()
        app = MainWindow(root)
        root.mainloop()
        
        logger.info("Приложение завершено")
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()