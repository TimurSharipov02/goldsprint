"""
Главное окно приложения Gold Sprint.
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging
from typing import Optional

from core.tournament import Tournament
from core.state_manager import StateManager
from core.sensor_manager import get_sensor_manager
from config import GUI_CONFIG

logger = logging.getLogger(__name__)


class MainWindow:
    """Главное окно приложения."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(GUI_CONFIG["window_title"])
        self.root.geometry(GUI_CONFIG["window_size"])
        
        # Инициализация компонентов
        self.tournament = Tournament()
        self.state_manager = StateManager()
        self.sensor_manager = get_sensor_manager()
        
        # Стили
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка последнего сохранения (если есть)
        self.auto_load_last_save()
        
        # Обновление статуса датчиков
        self.update_sensor_status()
        
        logger.info("Главное окно инициализировано")
    
    def setup_styles(self):
        """Настройка стилей Tkinter."""
        style = ttk.Style()
        
        # Используем тему 'clam' если доступна
        available_themes = style.theme_names()
        if GUI_CONFIG["theme"] in available_themes:
            style.theme_use(GUI_CONFIG["theme"])
        
        # Кастомные стили
        style.configure("Title.TLabel", font=("Arial", 16, "bold"))
        style.configure("Header.TLabel", font=("Arial", 12, "bold"))
        style.configure("Warning.TLabel", foreground="red")
        style.configure("Success.TLabel", foreground="green")
        
        style.configure("RaceTimer.TLabel", font=("Courier", 24, "bold"))
        style.configure("RaceDistance.TLabel", font=("Courier", 18))
        style.configure("RaceSpeed.TLabel", font=("Courier", 14))
    
    def create_widgets(self):
        """Создание виджетов интерфейса."""
        # Главный контейнер
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов строк и колонок
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(1, weight=1)
        
        # Верхняя панель
        self.create_top_bar(main_container)
        
        # Панель вкладок
        self.create_notebook(main_container)
        
        # Статусбар
        self.create_status_bar(main_container)
    
    def create_top_bar(self, parent):
        """Создание верхней панели с кнопками управления."""
        top_frame = ttk.Frame(parent)
        top_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Заголовок
        title_label = ttk.Label(
            top_frame, 
            text="🏁 Gold Sprint Race Manager", 
            style="Title.TLabel"
        )
        title_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Кнопки управления
        button_frame = ttk.Frame(top_frame)
        button_frame.pack(side=tk.RIGHT)
        
        ttk.Button(
            button_frame, 
            text="Сохранить турнир",
            command=self.save_tournament
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            button_frame, 
            text="Загрузить турнир",
            command=self.load_tournament
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            button_frame, 
            text="Сбросить турнир",
            command=self.reset_tournament
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            button_frame, 
            text="Тестовый заезд",
            command=self.open_test_race
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            button_frame, 
            text="Выход",
            command=self.root.quit
        ).pack(side=tk.LEFT, padx=2)
    
    def create_notebook(self, parent):
        """Создание панели с вкладками."""
        self.notebook = ttk.Notebook(parent)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Создаем вкладки
        from gui.pages.registration_page import RegistrationPage
        from gui.pages.sensor_check_page import SensorCheckPage
        from gui.pages.qualifying_page import QualifyingPage
        from gui.pages.playoff_page import PlayoffPage
        
        # Вкладка регистрации
        self.registration_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.registration_frame, text="Регистрация")
        self.registration_page = RegistrationPage(self.registration_frame, self.tournament)
        
        # Вкладка проверки датчиков
        self.sensor_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sensor_frame, text="Проверка датчиков")
        self.sensor_page = SensorCheckPage(self.sensor_frame, self.sensor_manager)
        
        # Вкладка отборочного этапа
        self.qualifying_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.qualifying_frame, text="Отборочный этап")
        self.qualifying_page = QualifyingPage(self.qualifying_frame, self.tournament, self.sensor_manager)
        
        # Вкладка плей-офф
        self.playoff_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.playoff_frame, text="Плей-офф")
        self.playoff_page = PlayoffPage(self.playoff_frame, self.tournament, self.sensor_manager)
        
        # Делаем страницы доступными как атрибуты главного окна
        self.registration_page_instance = self.registration_page
        self.qualifying_page_instance = self.qualifying_page
        self.playoff_page_instance = self.playoff_page
        
        # Привязка события смены вкладки
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

    def create_status_bar(self, parent):
        """Создание статусбара."""
        status_frame = ttk.Frame(parent, relief=tk.SUNKEN)
        status_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        # Статус турнира
        self.tournament_status_label = ttk.Label(
            status_frame, 
            text="Турнир: Регистрация"
        )
        self.tournament_status_label.pack(side=tk.LEFT, padx=5)
        
        # Статус датчиков
        self.sensor_status_label = ttk.Label(
            status_frame,
            text="Датчики: Проверяем..."
        )
        self.sensor_status_label.pack(side=tk.LEFT, padx=5)
        
        # Количество участников
        self.participants_label = ttk.Label(
            status_frame,
            text="Участников: 0"
        )
        self.participants_label.pack(side=tk.LEFT, padx=5)
        
        # Информация о сохранении
        self.save_status_label = ttk.Label(
            status_frame,
            text=""
        )
        self.save_status_label.pack(side=tk.RIGHT, padx=5)
    
    def on_tab_changed(self, event):
        """Обработчик смены вкладки."""
        selected_tab = self.notebook.index(self.notebook.select())
        tab_names = ["Регистрация", "Проверка датчиков", "Отборочный этап", "Плей-офф"]
        
        logger.info(f"Переключена вкладка: {tab_names[selected_tab]}")
        
        # Обновляем данные на активной вкладке
        if selected_tab == 0:  # Регистрация
            self.registration_page.refresh()
        elif selected_tab == 1:  # Проверка датчиков
            self.sensor_page.refresh()
        elif selected_tab == 2:  # Отборочный этап
            self.qualifying_page.refresh()
        elif selected_tab == 3:  # Плей-офф
            self.playoff_page.refresh()
        
        self.update_status_bar()
    
    def update_status_bar(self):
        """Обновление статусбара."""
        # Статус турнира
        stage = self.tournament.state.current_stage.value
        stage_display = {
            "registration": "Регистрация",
            "qualifying": "Отборочный этап",
            "playoff": "Плей-офф",
            "finished": "Завершен"
        }
        self.tournament_status_label.config(
            text=f"Турнир: {stage_display.get(stage, stage)}"
        )
        
        # Количество участников
        count = len(self.tournament.state.participants)
        self.participants_label.config(text=f"Участников: {count}")
        
        # Статус датчиков
        sensor_summary = self.sensor_manager.get_sensor_status_summary()
        connected_count = sum(1 for s in sensor_summary.values() if s["connected"])
        total_count = len(sensor_summary)
        
        sensor_text = f"Датчики: {connected_count}/{total_count}"
        if connected_count == total_count:
            self.sensor_status_label.config(style="Success.TLabel", text=sensor_text + " ✓")
        elif connected_count == 0:
            self.sensor_status_label.config(style="Warning.TLabel", text=sensor_text + " ✗")
        else:
            self.sensor_status_label.config(text=sensor_text)
    
    def update_sensor_status(self):
        """Периодическое обновление статуса датчиков."""
        self.update_status_bar()
        
        # Обновляем каждые 5 секунд
        self.root.after(5000, self.update_sensor_status)
    
    def save_tournament(self):
        """Сохранение турнира."""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".json.txt",
                filetypes=[("Текстовые файлы JSON", "*.json.txt"), ("Все файлы", "*.*")],
                initialdir="saves",
                initialfile="tournament.json.txt"
            )
            
            if filename:
                success = self.state_manager.save_tournament(self.tournament.state, filename)
                if success:
                    messagebox.showinfo("Успех", "Турнир успешно сохранен!")
                    self.save_status_label.config(
                        text=f"Сохранено: {self.tournament.state.last_modified}"
                    )
                else:
                    messagebox.showerror("Ошибка", "Не удалось сохранить турнир")
        
        except Exception as e:
            logger.error(f"Ошибка при сохранении: {e}")
            messagebox.showerror("Ошибка", f"Ошибка при сохранении: {e}")
    
    def load_tournament(self):
        """Загрузка турнира."""
        try:
            filename = filedialog.askopenfilename(
                defaultextension=".json.txt",
                filetypes=[("Текстовые файлы JSON", "*.json.txt"), ("Все файлы", "*.*")],
                initialdir="saves"
            )
            
            if filename:
                state = self.state_manager.load_tournament(filename)
                if state:
                    self.tournament = Tournament(state)
                    messagebox.showinfo("Успех", "Турнир успешно загружен!")
                    
                    # Обновляем все страницы
                    self.registration_page.set_tournament(self.tournament)
                    self.qualifying_page.set_tournament(self.tournament)
                    self.playoff_page.set_tournament(self.tournament)
                    
                    self.update_status_bar()
                    self.on_tab_changed(None)  # Обновляем активную вкладку
                else:
                    messagebox.showerror("Ошибка", "Не удалось загрузить турнир")
        
        except Exception as e:
            logger.error(f"Ошибка при загрузке: {e}")
            messagebox.showerror("Ошибка", f"Ошибка при загрузке: {e}")
    
    def auto_load_last_save(self):
        """Автозагрузка последнего сохранения."""
        try:
            save_files = self.state_manager.get_save_files()
            if save_files:
                # Берем самый свежий файл
                latest_file = save_files[0]
                state = self.state_manager.load_tournament(latest_file.name)
                if state:
                    self.tournament = Tournament(state)
                    logger.info(f"Автозагружен турнир из {latest_file}")
                    
                    # Обновляем все страницы
                    self.registration_page.set_tournament(self.tournament)
                    self.qualifying_page.set_tournament(self.tournament)
                    self.playoff_page.set_tournament(self.tournament)
        except Exception as e:
            logger.warning(f"Не удалось выполнить автозагрузку: {e}")
    
    def reset_tournament(self):
        """Сброс турнира."""
        if messagebox.askyesno("Подтверждение", 
                              "Вы уверены, что хотите сбросить турнир?\nВсе данные будут потеряны."):
            self.tournament.reset_tournament()
            messagebox.showinfo("Сброс", "Турнир сброшен")
            
            # Обновляем все страницы
            self.registration_page.set_tournament(self.tournament)
            self.qualifying_page.set_tournament(self.tournament)
            self.playoff_page.set_tournament(self.tournament)
            
            self.update_status_bar()
            self.on_tab_changed(None)
    
    def open_test_race(self):
        """Открытие окна тестового заезда."""
        from gui.pages.test_race_page import TestRaceWindow
        
        test_window = tk.Toplevel(self.root)
        test_race = TestRaceWindow(
            test_window, 
            self.sensor_manager,
            self.tournament
        )
        
        # Делаем окно модальным
        test_window.transient(self.root)
        test_window.grab_set()
        test_window.focus_set()
        
        # Ждем закрытия окна
        self.root.wait_window(test_window)
    
    def run(self):
        """Запуск главного цикла."""
        logger.info("Запуск главного цикла приложения")
        self.root.mainloop()