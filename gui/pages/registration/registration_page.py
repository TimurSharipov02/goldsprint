"""
Страница регистрации участников.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging

from .registration_logic import RegistrationLogic
from .registration_ui import RegistrationUI

logger = logging.getLogger(__name__)


class RegistrationPage:
    """Страница регистрации участников."""
    
    def __init__(self, parent, tournament, on_qualifying_started=None):
        self.parent = parent
        self.tournament = tournament
        self.on_qualifying_started = on_qualifying_started
        
        
        # Инициализация компонентов
        self.logic = RegistrationLogic(tournament)
        self.ui = RegistrationUI(parent, self)
        
        self.refresh()
    
    def refresh(self):
        """Обновление отображения списка участников."""
        self.ui.refresh(self.tournament.state.participants, self.tournament.state.current_stage.value)
    
    def register_participant(self):
        """Регистрация одного участника."""
        name = self.ui.get_name_entry_value()
        
        if not name:
            messagebox.showwarning("Внимание", "Введите имя участника")
            return
        
        result = self.logic.register_single_participant(name)
        
        if result["success"]:
            self.ui.clear_name_entry()
            self.refresh()
            self.ui.show_success_status(f"Зарегистрирован: {name}")
            self.ui.focus_name_entry()
            logger.info(f"Зарегистрирован участник: {name}")
        else:
            messagebox.showerror("Ошибка", result["message"])
    
    def register_bulk_participants(self):
        """Массовая регистрация участников."""
        text = self.ui.get_bulk_names_text()
        
        if not text:
            messagebox.showwarning("Внимание", "Введите имена участников")
            return
        
        result = self.logic.register_bulk_participants(text)
        
        self.ui.clear_bulk_names_text()
        self.refresh()
        
        if result["skipped_names"]:
            messagebox.showinfo("Результат массовой регистрации", result["message"])
        else:
            self.ui.show_success_status(f"Зарегистрировано {result['registered_count']} участников")
    
    def remove_selected_participant(self):
        """Удаление выбранного участника."""
        selection = self.ui.get_selected_participant()
        
        if not selection:
            messagebox.showwarning("Внимание", "Выберите участника для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", f"Удалить участника {selection['name']}?"):
            success = self.logic.remove_participant(selection['id'])
            
            if success:
                self.refresh()
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить участника. Возможно, отбор уже начат.")
    
    def clear_participants(self):
        """Очистка списка участников."""
        if not self.tournament.state.participants:
            return
        
        count = len(self.tournament.state.participants)
        if messagebox.askyesno("Подтверждение", 
                              f"Удалить всех участников ({count} чел.)?\nЭто действие нельзя отменить."):
            self.logic.clear_all_participants()
            self.refresh()
            self.ui.show_warning_status("Список участников очищен")
            logger.info("Список участников очищен")
    
    def start_qualifying(self):
        """Начало отборочного этапа."""
        result = self.logic.can_start_qualifying()
        
        if not result["can_start"]:
            if not result.get("ask_confirmation", False):
                messagebox.showerror("Ошибка", result["message"])
                return
            
            if not messagebox.askyesno("Подтверждение", result["message"]):
                return
        
        if messagebox.askyesno("Начало отбора", 
                              f"Начать отборочный этап с {len(self.tournament.state.participants)} участниками?\n"
                              f"Будет сформировано {len(self.tournament.state.participants) // 2} пар."):
            success = self.logic.start_qualifying_stage()
            
            if success:
                self.refresh()
                if callable(self.on_qualifying_started):
                    self.on_qualifying_started()
            else:
                messagebox.showerror("Ошибка", "Не удалось начать отборочный этап")
    
    def set_tournament(self, tournament):
        """Обновление ссылки на турнир."""
        self.tournament = tournament
        self.logic.set_tournament(tournament)
        self.refresh()

    def set_on_qualifying_started(self, callback):
            """Установить callback для переключения вкладки."""
            self.on_qualifying_started = callback