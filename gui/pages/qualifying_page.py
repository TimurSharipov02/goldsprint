"""
Страница отборочного этапа.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging
import time
import random
from typing import Optional

from gui.widgets.race_display import RaceDisplay

logger = logging.getLogger(__name__)


class QualifyingPage:
    """Страница отборочного этапа."""
    
    def __init__(self, parent, tournament, sensor_manager):
        self.parent = parent
        self.tournament = tournament
        self.sensor_manager = sensor_manager
        
        # Состояние заезда
        self.current_pair_index = 0
        self.qualifying_pairs = []
        self.is_racing = False
        self.race_start_time = 0
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        self.rider1_sensor = None
        self.rider2_sensor = None
        
        self.create_widgets()
        self.refresh()
        
        # Запускаем обновление данных
        self.update_sensor_data()
        
        logger.info("Страница отборочного этапа инициализирована")
    
    def create_widgets(self):
        """Создание виджетов страницы."""
        # Основной контейнер
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Верхняя панель - управление
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Информация о турнире
        info_frame = ttk.LabelFrame(control_frame, text="Информация", padding="10")
        info_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        self.stage_label = ttk.Label(info_frame, text="Этап: Отбор не начат")
        self.stage_label.pack(anchor=tk.W)
        
        self.participants_label = ttk.Label(info_frame, text="Участников: 0")
        self.participants_label.pack(anchor=tk.W)
        
        self.completed_label = ttk.Label(info_frame, text="Завершено заездов: 0/0")
        self.completed_label.pack(anchor=tk.W)
        
        # Управление заездом
        race_control_frame = ttk.LabelFrame(control_frame, text="Управление заездом", padding="10")
        race_control_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        # Выбор датчиков
        sensor_frame = ttk.Frame(race_control_frame)
        sensor_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(sensor_frame, text="Датчик 1 (левый):").pack(side=tk.LEFT)
        self.sensor1_combo = ttk.Combobox(sensor_frame, values=[], width=25, state="readonly")
        self.sensor1_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        ttk.Label(sensor_frame, text="Датчик 2 (правый):").pack(side=tk.LEFT)
        self.sensor2_combo = ttk.Combobox(sensor_frame, values=[], width=25, state="readonly")
        self.sensor2_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # Текущая пара (только для информации)
        pair_frame = ttk.Frame(race_control_frame)
        pair_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(pair_frame, text="Текущая пара:").pack(anchor=tk.W)
        self.current_pair_label = ttk.Label(
            pair_frame, 
            text="Не назначена", 
            font=("Arial", 10, "bold")
        )
        self.current_pair_label.pack(anchor=tk.W)
        
        # Кнопки управления
        button_frame = ttk.Frame(race_control_frame)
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
        
        self.next_btn = ttk.Button(
            button_frame,
            text="Следующая пара",
            command=self.next_pair,
            width=15
        )
        self.next_btn.pack(side=tk.LEFT)
        
        # Панель результатов отбора
        results_frame = ttk.LabelFrame(control_frame, text="Рейтинг отбора", padding="10")
        results_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Таблица результатов
        columns = ("Место", "Участник", "Дистанция (м)")
        self.results_tree = ttk.Treeview(
            results_frame,
            columns=columns,
            show="headings",
            height=8
        )
        
        # Настройка колонок
        self.results_tree.heading("Место", text="Место")
        self.results_tree.heading("Участник", text="Участник")
        self.results_tree.heading("Дистанция (м)", text="Дистанция (м)")
        
        self.results_tree.column("Место", width=60, anchor=tk.CENTER)
        self.results_tree.column("Участник", width=150, anchor=tk.W)
        self.results_tree.column("Дистанция (м)", width=100, anchor=tk.CENTER)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Кнопка завершения отбора
        self.finish_qualifying_btn = ttk.Button(
            results_frame,
            text="Завершить отбор",
            command=self.finish_qualifying,
            state=tk.DISABLED
        )
        self.finish_qualifying_btn.pack(pady=(10, 0))
        
        # Основной виджет заезда
        self.race_display = RaceDisplay(main_frame, race_duration_sec=40)
        self.race_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.race_display.set_race_finished_callback(self.on_race_finished)
        
        # Статусная строка
        self.status_label = ttk.Label(main_frame, text="Готов к работе", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, pady=(5, 0))
    
    def refresh(self):
        """Обновление всех данных на странице."""
        # Обновляем информацию о турнире
        stage = self.tournament.state.current_stage.value
        stage_display = {
            "registration": "Регистрация",
            "qualifying": "Отборочный этап",
            "playoff": "Плей-офф",
            "finished": "Завершен"
        }
        
        logger.info(f"Текущий этап турнира: {stage} ({stage_display.get(stage, stage)})")
        self.stage_label.config(text=f"Этап: {stage_display.get(stage, stage)}")
        
        # Очищаем пары если этап изменился
        if stage != "qualifying":
            self.qualifying_pairs = []
            self.current_pair_index = 0
            logger.info("Очищены пары отбора (этап изменился)")
        
        # Обновляем количество участников
        participants_count = len(self.tournament.state.participants)
        self.participants_label.config(text=f"Участников: {participants_count}")
        
        # ВСЕГДА обновляем комбобоксы датчиков
        sensors = self.sensor_manager.get_all_sensors()
        sensor_names = [s.name for s in sensors]
        logger.info(f"Доступные датчики ({len(sensor_names)}): {sensor_names}")
        self.sensor1_combo['values'] = sensor_names
        self.sensor2_combo['values'] = sensor_names
        
        # Выбираем датчики по умолчанию если не выбраны
        if sensor_names:
            if not self.sensor1_combo.get():
                self.sensor1_combo.set(sensor_names[0])
                logger.info(f"Установлен датчик 1 по умолчанию: {sensor_names[0]}")
            if not self.sensor2_combo.get() and len(sensor_names) > 1:
                self.sensor2_combo.set(sensor_names[1])
                logger.info(f"Установлен датчик 2 по умолчанию: {sensor_names[1]}")
        
        # Если отбор начат, формируем пары и показываем первую
        if stage == "qualifying":
            logger.info("Отборочный этап активен, формирую пары...")
            if not self.qualifying_pairs:
                self._generate_qualifying_pairs()
            else:
                logger.info(f"Пары уже сформированы: {len(self.qualifying_pairs)} пар")
            
            # Показываем текущую пару
            self._show_current_pair()
        else:
            logger.info(f"Отборочный этап не активен, текущий этап: {stage}")
            self.current_pair_label.config(text="Не назначена")
        
        # Обновляем рейтинг отбора
        self._update_qualifying_results()
        
        # Обновляем состояние кнопок
        self._update_controls_state()
        
        logger.info("Страница отборочного этапа обновлена")
    
    def _generate_qualifying_pairs(self):
        """Генерация случайных пар для отборочного этапа."""
        participants = self.tournament.state.participants
        
        # Проверяем четное количество участников
        if len(participants) % 2 != 0:
            messagebox.showwarning("Нечетное количество", 
                                 f"Участников: {len(participants)}. Для отбора нужно четное количество.\n"
                                 "Последний участник будет автоматически исключен из отбора.")
            # Убираем последнего участника
            participants = participants[:-1]
        
        if len(participants) < 2:
            messagebox.showerror("Ошибка", "Недостаточно участников для отбора (минимум 2)")
            return
        
        participant_ids = [p.id for p in participants]
        
        # Перемешиваем случайным образом
        random.shuffle(participant_ids)
        
        # Разбиваем на пары
        self.qualifying_pairs = []
        for i in range(0, len(participant_ids), 2):
            if i + 1 < len(participant_ids):
                pair = (participant_ids[i], participant_ids[i + 1])
                self.qualifying_pairs.append(pair)
        
        self.current_pair_index = 0
        logger.info(f"Сгенерировано {len(self.qualifying_pairs)} случайных пар для отбора")
        
        # Показываем первую пару
        self._show_current_pair()
    
    def _show_current_pair(self):
        """Отображение текущей пары участников."""
        if self.current_pair_index >= len(self.qualifying_pairs):
            logger.warning(f"Индекс пары {self.current_pair_index} выходит за пределы")
            self.current_pair_label.config(text="Все пары завершены")
            return
        
        pair = self.qualifying_pairs[self.current_pair_index]
        logger.debug(f"Показываю пару {self.current_pair_index}: {pair}")
        
        participant1 = self.tournament.get_participant_by_id(pair[0])
        participant2 = self.tournament.get_participant_by_id(pair[1])
        
        if participant1 and participant2:
            pair_text = f"{participant1.name} vs {participant2.name}"
            self.current_pair_label.config(text=pair_text)
            
            # Устанавливаем имена в виджет заезда
            self.race_display.set_riders(participant1.name, participant2.name)
            
            # Обновляем статус
            completed = self.current_pair_index
            total = len(self.qualifying_pairs)
            self.completed_label.config(text=f"Завершено заездов: {completed}/{total}")
            
            self.status_label.config(
                text=f"Пара {self.current_pair_index + 1} из {total}: {pair_text}",
                foreground="black"
            )
        else:
            logger.error(f"Не удалось найти участников для пары: {pair}")
            self.current_pair_label.config(text="Ошибка: участники не найдены")
    
    def _update_qualifying_results(self):
        """Обновление таблицы результатов отбора."""
        # Очищаем таблицу
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Получаем отсортированный рейтинг
        ranking = self.tournament.get_qualifying_ranking()
        
        # Заполняем таблицу
        for i, (participant, distance) in enumerate(ranking, 1):
            self.results_tree.insert(
                "", 
                tk.END, 
                values=(i, participant.name, f"{distance:.2f}")
            )
    
    def _update_controls_state(self):
        """Обновление состояния элементов управления."""
        stage = self.tournament.state.current_stage.value
        logger.info(f"Обновление состояния кнопок. Этап: {stage}")
        
        if stage != "qualifying":
            # Отбор еще не начат или уже завершен
            logger.warning(f"Отбор не активен! Этап: {stage}")
            self.start_btn.config(state=tk.DISABLED)
            self.next_btn.config(state=tk.DISABLED)
            self.finish_qualifying_btn.config(state=tk.DISABLED)
            self.status_label.config(text=f"Отборочный этап не активен (текущий: {stage})", foreground="gray")
            return
        
        # Отбор активен
        logger.info("Отбор активен, проверяю условия для старта...")
        
        # Проверяем условия для старта
        has_sensor1 = bool(self.sensor1_combo.get())
        has_sensor2 = bool(self.sensor2_combo.get())
        diff_sensors = self.sensor1_combo.get() != self.sensor2_combo.get()
        has_current_pair = self.current_pair_index < len(self.qualifying_pairs)
        
        can_start = (
            not self.is_racing and
            has_sensor1 and
            has_sensor2 and
            diff_sensors and
            has_current_pair
        )
        
        logger.info(f"Условия для старта: "
                   f"racing={self.is_racing}, "
                   f"sensor1={has_sensor1} ('{self.sensor1_combo.get()}'), "
                   f"sensor2={has_sensor2} ('{self.sensor2_combo.get()}'), "
                   f"diff_sensors={diff_sensors}, "
                   f"has_pair={has_current_pair}")
        
        logger.info(f"Кнопка 'Старт' доступна: {can_start}")
        
        self.start_btn.config(state=tk.NORMAL if can_start else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if not self.is_racing and has_current_pair else tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL if self.is_racing else tk.DISABLED)
        
        # Кнопка завершения отбора
        all_participants_have_results = len(self.tournament.state.qualifying_results) >= len(self.tournament.state.participants)
        self.finish_qualifying_btn.config(state=tk.NORMAL if all_participants_have_results else tk.DISABLED)
        
        if not can_start:
            # Логируем причину почему нельзя стартовать
            if self.is_racing:
                logger.warning("Нельзя стартовать: заезд уже идет")
            elif not has_sensor1:
                logger.warning("Нельзя стартовать: не выбран датчик 1")
            elif not has_sensor2:
                logger.warning("Нельзя стартовать: не выбран датчик 2")
            elif not diff_sensors:
                logger.warning("Нельзя стартовать: выбраны одинаковые датчики")
            elif not has_current_pair:
                logger.warning("Нельзя стартовать: нет доступных пар")
    
    def update_sensor_data(self):
        """Обновление данных с датчиков в реальном времени."""
        if self.is_racing and self.rider1_sensor and self.rider2_sensor:
            try:
                # Получаем данные с датчиков
                data1 = self.rider1_sensor.data
                data2 = self.rider2_sensor.data
                
                # Обновляем отображение (реальная скорость без задержек)
                self.race_display.update_rider_data(1, data1.distance_m, data1.speed_kmh)
                self.race_display.update_rider_data(2, data2.distance_m, data2.speed_kmh)
                
                # Сохраняем финальные дистанции
                self.rider1_distance = data1.distance_m
                self.rider2_distance = data2.distance_m
                
            except Exception as e:
                logger.error(f"Ошибка обновления данных датчиков: {e}")
        
        # Повторяем через 100 мс
        self.parent.after(100, self.update_sensor_data)
    
    def start_race(self):
        """Старт заезда."""
        logger.info("Нажата кнопка 'Старт заезда'")
        
        # Проверяем условия
        if not self._validate_race_start():
            return
        
        # Получаем выбранные датчики
        sensor1_name = self.sensor1_combo.get()
        sensor2_name = self.sensor2_combo.get()
        logger.debug(f"Выбранные датчики: {sensor1_name}, {sensor2_name}")
        
        # Находим датчики по именам
        sensors = self.sensor_manager.get_all_sensors()
        self.rider1_sensor = next((s for s in sensors if s.name == sensor1_name), None)
        self.rider2_sensor = next((s for s in sensors if s.name == sensor2_name), None)
        
        if not self.rider1_sensor:
            logger.error(f"Датчик не найден: {sensor1_name}")
            messagebox.showerror("Ошибка", f"Датчик '{sensor1_name}' не найден")
            return
        
        if not self.rider2_sensor:
            logger.error(f"Датчик не найден: {sensor2_name}")
            messagebox.showerror("Ошибка", f"Датчик '{sensor2_name}' не найден")
            return
        
        # Проверяем подключение датчиков
        if self.rider1_sensor.status.value != "connected":
            logger.error(f"Датчик {sensor1_name} не подключен. Статус: {self.rider1_sensor.status.value}")
            messagebox.showerror("Ошибка", f"Датчик '{sensor1_name}' не подключен")
            return
        
        if self.rider2_sensor.status.value != "connected":
            logger.error(f"Датчик {sensor2_name} не подключен. Статус: {self.rider2_sensor.status.value}")
            messagebox.showerror("Ошибка", f"Датчик '{sensor2_name}' не подключен")
            return
        
        # Получаем текущую пару
        pair = self.qualifying_pairs[self.current_pair_index]
        participant1 = self.tournament.get_participant_by_id(pair[0])
        participant2 = self.tournament.get_participant_by_id(pair[1])
        
        if not participant1 or not participant2:
            messagebox.showerror("Ошибка", "Не удалось найти участников текущей пары")
            return
        
        logger.debug(f"Имена участников: {participant1.name}, {participant2.name}")
        
        # Сбрасываем данные заезда на датчиках
        logger.debug("Сбрасываю данные заезда на датчиках")
        self.sensor_manager.reset_all_race_data()
        
        # Устанавливаем имена гонщиков
        self.race_display.set_riders(participant1.name, participant2.name)
        
        # Запускаем обратный отсчет
        self.is_racing = True
        self.race_start_time = time.time()
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        
        self.start_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.next_btn.config(state=tk.DISABLED)
        
        self.status_label.config(text="Обратный отсчет...", foreground="orange")
        
        logger.info(f"Старт заезда: {participant1.name} vs {participant2.name}")
        self.race_display.start_countdown(3)
    
    def _validate_race_start(self):
        """Проверка условий для старта заезда."""
        logger.debug("Проверка условий для старта заезда")
        
        # Проверяем, что выбраны датчики
        if not self.sensor1_combo.get():
            messagebox.showerror("Ошибка", "Выберите датчик для участника 1")
            return False
        
        if not self.sensor2_combo.get():
            messagebox.showerror("Ошибка", "Выберите датчик для участника 2")
            return False
        
        # Проверяем, что выбраны разные датчики
        if self.sensor1_combo.get() == self.sensor2_combo.get():
            messagebox.showerror("Ошибка", "Выберите разные датчики для участников")
            return False
        
        # Проверяем, что есть текущая пара
        if self.current_pair_index >= len(self.qualifying_pairs):
            messagebox.showerror("Ошибка", "Нет доступных пар для заезда")
            return False
        
        logger.debug("Все условия для старта выполнены")
        return True
    
    def on_race_finished(self):
        """Обработчик завершения заезда."""
        logger.info("Заезд завершен, обработка результатов")
        self.is_racing = False
        
        # Получаем текущую пару
        pair = self.qualifying_pairs[self.current_pair_index]
        participant1 = self.tournament.get_participant_by_id(pair[0])
        participant2 = self.tournament.get_participant_by_id(pair[1])
        
        if not participant1 or not participant2:
            logger.error("Не удалось найти участников для сохранения результатов")
            return
        
        # Определяем победителя
        if self.rider1_distance > self.rider2_distance:
            self.race_display.set_winner(1, self.rider1_distance)
            winner_num = 1
            logger.info(f"Победитель: {participant1.name} ({self.rider1_distance:.2f} м)")
        elif self.rider2_distance > self.rider1_distance:
            self.race_display.set_winner(2, self.rider2_distance)
            winner_num = 2
            logger.info(f"Победитель: {participant2.name} ({self.rider2_distance:.2f} м)")
        else:
            self.race_display.set_tie(self.rider1_distance)
            winner_num = 0
            logger.info(f"Ничья ({self.rider1_distance:.2f} м)")
        
        # Сохраняем результаты в турнир
        self.tournament.add_qualifying_result(participant1.id, self.rider1_distance)
        self.tournament.add_qualifying_result(participant2.id, self.rider2_distance)
        
        # Обновляем таблицу результатов
        self._update_qualifying_results()
        
        # Обновляем UI
        self.start_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL)
        
        self.status_label.config(text="Заезд завершен. Результаты сохранены.", foreground="green")
        
        # Автоматически переходим к следующей паре
        self.current_pair_index += 1
        if self.current_pair_index < len(self.qualifying_pairs):
            self._show_current_pair()
            self.race_display.reset_display()
        else:
            self.status_label.config(text="Все заезды отбора завершены!", foreground="blue")
            self.current_pair_label.config(text="Все пары завершены")
    
    def cancel_race(self):
        """Отмена текущего заезда."""
        logger.info("Отмена заезда")
        self.is_racing = False
        self.race_display.reset_display()
        
        self.start_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL)
        
        self.status_label.config(text="Заезд отменен", foreground="red")
    
    def next_pair(self):
        """Переход к следующей паре."""
        logger.info("Переход к следующей паре")
        
        if self.current_pair_index >= len(self.qualifying_pairs):
            messagebox.showinfo("Информация", "Все пары уже завершены")
            return
        
        self._show_current_pair()
        self.race_display.reset_display()
        self.status_label.config(text="Готов к следующему заезду", foreground="black")
    
    def finish_qualifying(self):
        """Завершение отборочного этапа."""
        # Проверяем, что все участники имеют результаты
        participants_with_results = len(self.tournament.state.qualifying_results)
        total_participants = len(self.tournament.state.participants)
        
        if participants_with_results < total_participants:
            messagebox.showwarning("Не все заезды завершены", 
                                 f"Завершено заездов для {participants_with_results} из {total_participants} участников.")
            return
        
        if messagebox.askyesno("Завершение отбора", 
                              "Завершить отборочный этап и перейти к плей-офф?\n"
                              "Будут отобраны 16 лучших участников."):
            success = self.tournament.finish_qualifying()
            if success:
                messagebox.showinfo("Успех", "Отборочный этап завершен! Сетка плей-офф сформирована.")
                self.refresh()
                logger.info("Отборочный этап завершен")
            else:
                messagebox.showerror("Ошибка", "Не удалось завершить отборочный этап")
    
    def set_tournament(self, tournament):
        """Обновление ссылки на турнир."""
        self.tournament = tournament
        self.refresh()