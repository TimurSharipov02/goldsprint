import customtkinter as ctk
from gui.styles import AppStyles
from gui.connection_frame import ConnectionFrame
from gui.race_frame import RaceFrame

class GoldSprintApp(ctk.CTk):
    """Главное окно приложения GoldSprint"""
    
    def __init__(self, sensor_manager, tournament=None, state_manager=None):
        super().__init__()
        self.sensor_manager = sensor_manager
        self.tournament = tournament
        self.state_manager = state_manager
        
        self.setup_window()
        self.setup_frames()
        self.show_connection_frame()
    
    def setup_window(self):
        """Настройка главного окна"""
        AppStyles.setup_theme()
        
        self.title("🏁 GOLDSPRINT RACE SYSTEM")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Центрирование окна
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_frames(self):
        """Настройка фреймов приложения"""
        # Контейнер для фреймов
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Создаем фреймы
        self.connection_frame = ConnectionFrame(
            self.container, 
            sensor_manager=self.sensor_manager,
            tournament=self.tournament,
            state_manager=self.state_manager,
            show_race_callback=self.show_race_frame
        )
        self.race_frame = RaceFrame(
            self.container,
            sensor_manager=self.sensor_manager,
            tournament=self.tournament,
            state_manager=self.state_manager,
            show_connection_callback=self.show_connection_frame
        )
        
        # Скрываем все фреймы
        self.hide_all_frames()
    
    def hide_all_frames(self):
        """Скрыть все фреймы"""
        for frame in [self.connection_frame, self.race_frame]:
            frame.pack_forget()
    
    def show_connection_frame(self):
        """Показать экран подключения"""
        self.hide_all_frames()
        self.connection_frame.pack(fill="both", expand=True)
    
    def show_race_frame(self):
        """Показать экран заезда"""
        self.hide_all_frames()
        self.race_frame.pack(fill="both", expand=True)