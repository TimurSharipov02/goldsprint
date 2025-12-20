"""
Страница плей-офф.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from typing import Optional

from gui.widgets.race_display import RaceDisplay

logger = logging.getLogger(__name__)


class PlayoffPage:
    """Страница плей-офф."""
    
    def __init__(self, parent, tournament, sensor_manager):
        self.parent = parent
        self.tournament = tournament
        self.sensor_manager = sensor_manager
        
        self.create_widgets()
        self.refresh()
        
        logger.info("Страница плей-офф инициализирована")
    
    def create_widgets(self):
        """Создание виджетов страницы."""
        # Основной контейнер
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Левая панель - сетка плей-офф
        left_frame = ttk.LabelFrame(main_frame, text="Турнирная сетка", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Создаем виджет для отображения сетки
        self.bracket_canvas = tk.Canvas(left_frame, bg='white')
        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.bracket_canvas.yview)
        self.bracket_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.bracket_frame = ttk.Frame(self.bracket_canvas)
        self.canvas_window = self.bracket_canvas.create_window((0, 0), window=self.bracket_frame, anchor="nw")
        
        self.bracket_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязка изменения размера
        self.bracket_frame.bind("<Configure>", self._on_frame_configure)
        
        # Правая панель - текущий заезд
        right_frame = ttk.LabelFrame(main_frame, text="Текущий заезд", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Информация о раунде
        self.round_label = ttk.Label(
            right_frame,
            text="",
            font=("Arial", 14, "bold")
        )
        self.round_label.pack(pady=(0, 10))
        
        # Выбор датчиков
        sensor_frame = ttk.Frame(right_frame)
        sensor_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(sensor_frame, text="Датчик 1 (левый):").pack(side=tk.LEFT)
        self.sensor1_combo = ttk.Combobox(sensor_frame, values=[], width=20, state="readonly")
        self.sensor1_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        ttk.Label(sensor_frame, text="Датчик 2 (правый):").pack(side=tk.LEFT)
        self.sensor2_combo = ttk.Combobox(sensor_frame, values=[], width=20, state="readonly")
        self.sensor2_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # Виджет заезда
        self.race_display = RaceDisplay(right_frame, race_duration_sec=20)
        self.race_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Кнопки управления
        button_frame = ttk.Frame(right_frame)
        button_frame.pack(fill=tk.X)
        
        self.start_btn = ttk.Button(
            button_frame,
            text="Старт заезда",
            command=self.start_race,
            width=15
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.cancel_btn = ttk.Button(
            button_frame,
            text="Отмена",
            command=self.cancel_race,
            width=15,
            state=tk.DISABLED
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Статус
        self.status_label = ttk.Label(right_frame, text="", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, pady=(5, 0))
    
    def _on_frame_configure(self, event=None):
        """Обработчик изменения размера фрейма."""
        self.bracket_canvas.configure(scrollregion=self.bracket_canvas.bbox("all"))
    
    def refresh(self):
        """Обновление всех данных на странице."""
        # Обновляем комбобоксы датчиков
        sensors = self.sensor_manager.get_all_sensors()
        sensor_names = [s.name for s in sensors]
        self.sensor1_combo['values'] = sensor_names
        self.sensor2_combo['values'] = sensor_names
        
        # Выбираем датчики по умолчанию если не выбраны
        if not self.sensor1_combo.get() and sensor_names:
            self.sensor1_combo.set(sensor_names[0])
        if not self.sensor2_combo.get() and len(sensor_names) > 1:
            self.sensor2_combo.set(sensor_names[1])
        
        # Обновляем сетку плей-офф
        self._update_bracket_display()
        
        # Обновляем информацию о текущем раунде
        self._update_round_info()
        
        logger.debug("Страница плей-офф обновлена")
    
    def _update_bracket_display(self):
        """Обновление отображения турнирной сетки."""
        # Очищаем старые виджеты
        for widget in self.bracket_frame.winfo_children():
            widget.destroy()
        
        bracket = self.tournament.state.bracket
        
        # Создаем отображение для каждого раунда
        rounds = [
            ("1/8 финала", bracket.round_of_16),
            ("1/4 финала", bracket.quarterfinals),
            ("1/2 финала", bracket.semifinals),
            ("Финал", [bracket.final] if bracket.final else [])
        ]
        
        for round_name, pairs in rounds:
            if not pairs:
                continue
            
            # Заголовок раунда
            round_label = ttk.Label(
                self.bracket_frame,
                text=round_name,
                font=("Arial", 12, "bold")
            )
            round_label.pack(anchor=tk.W, pady=(10, 5))
            
            # Отображаем пары
            for pair in pairs:
                self._create_pair_display(pair)
    
    def _create_pair_display(self, pair):
        """Создание отображения для одной пары."""
        pair_frame = ttk.Frame(self.bracket_frame, relief=tk.RAISED, borderwidth=1)
        pair_frame.pack(fill=tk.X, pady=2, padx=5)
        
        # Получаем имена участников
        participant1 = self.tournament.get_participant_by_id(pair.participant1_id) if pair.participant1_id else None
        participant2 = self.tournament.get_participant_by_id(pair.participant2_id) if pair.participant2_id else None
        
        name1 = participant1.name if participant1 else "?"
        name2 = participant2.name if participant2 else "?"
        
        # Результаты
        result1 = f"{pair.distance1:.1f} м" if pair.distance1 > 0 else ""
        result2 = f"{pair.distance2:.1f} м" if pair.distance2 > 0 else ""
        
        # Определяем победителя
        if pair.winner_id:
            winner_style = "Success.TLabel"
            loser_style = ""
            if pair.winner_id == pair.participant1_id:
                name1 = f"🏆 {name1}"
            else:
                name2 = f"🏆 {name2}"
        else:
            winner_style = ""
            loser_style = ""
        
        # Участник 1
        label1 = ttk.Label(pair_frame, text=name1, width=20, anchor=tk.W)
        label1.grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        if pair.winner_id == pair.participant1_id:
            label1.config(style=winner_style)
        
        result_label1 = ttk.Label(pair_frame, text=result1, width=8)
        result_label1.grid(row=0, column=1, padx=5, pady=2)
        
        # Участник 2
        label2 = ttk.Label(pair_frame, text=name2, width=20, anchor=tk.W)
        label2.grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        if pair.winner_id == pair.participant2_id:
            label2.config(style=winner_style)
        
        result_label2 = ttk.Label(pair_frame, text=result2, width=8)
        result_label2.grid(row=1, column=1, padx=5, pady=2)
        
        # ID пары (скрытый)
        pair_id_label = ttk.Label(pair_frame, text=pair.id, font=("Arial", 6))
        pair_id_label.grid(row=0, column=2, rowspan=2, padx=5)
    
    def _update_round_info(self):
        """Обновление информации о текущем раунде."""
        current_pairs = self.tournament.get_current_playoff_pairs()
        
        if not current_pairs:
            self.round_label.config(text="Все заезды завершены!")
            self.start_btn.config(state=tk.DISABLED)
            self.status_label.config(text="Турнир завершен", foreground="blue")
            return
        
        # Берем первую незавершенную пару
        current_pair = current_pairs[0]
        
        # Получаем имена участников
        participant1 = self.tournament.get_participant_by_id(current_pair.participant1_id)
        participant2 = self.tournament.get_participant_by_id(current_pair.participant2_id)
        
        if participant1 and participant2:
            self.round_label.config(
                text=f"Следующий заезд:\n{participant1.name} vs {participant2.name}"
            )
            
            # Устанавливаем имена в виджет заезда
            self.race_display.set_riders(participant1.name, participant2.name)
            self.race_display.reset_display()
            
            self.start_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Готов к заезду", foreground="black")
        else:
            self.round_label.config(text="Ошибка: участники не найдены")
            self.start_btn.config(state=tk.DISABLED)
    
    def start_race(self):
        """Старт заезда плей-офф."""
        # Здесь будет логика запуска заезда плей-офф
        # Аналогично отборочному этапу, но с сохранением в сетку
        messagebox.showinfo("Информация", "Функция старта заезда плей-офф в разработке")
    
    def cancel_race(self):
        """Отмена заезда."""
        # Здесь будет логика отмены заезда
        pass
    
    def set_tournament(self, tournament):
        """Обновление ссылки на турнир."""
        self.tournament = tournament
        self.refresh()