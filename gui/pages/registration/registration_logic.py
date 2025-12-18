"""
Бизнес-логика для страницы регистрации.
"""


class RegistrationLogic:
    """Обработка бизнес-логики регистрации участников."""
    
    def __init__(self, tournament):
        self.tournament = tournament
    
    def register_single_participant(self, name):
        """Регистрация одного участника."""
        if len(name) < 2:
            return {
                "success": False,
                "message": "Имя должно содержать минимум 2 символа"
            }
        
        # Проверяем, нет ли уже участника с таким именем
        for participant in self.tournament.state.participants:
            if participant.name.lower() == name.lower():
                return {
                    "success": False,
                    "message": f"Участник с именем '{name}' уже зарегистрирован"
                }
        
        try:
            participant_id = self.tournament.register_participant(name)
            return {
                "success": True,
                "participant_id": participant_id
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Не удалось зарегистрировать участника: {e}"
            }
    
    def register_bulk_participants(self, text):
        """Массовая регистрация участников."""
        names = [name.strip() for name in text.split('\n') if name.strip()]
        
        if len(names) > 32:
            return {
                "success": False,
                "message": f"Максимум 32 участника. Указано: {len(names)}",
                "registered_count": 0,
                "skipped_names": []
            }
        
        registered_count = 0
        skipped_names = []
        
        for name in names:
            if len(name) < 2:
                skipped_names.append(f"{name} (слишком короткое)")
                continue
            
            # Проверяем дубликаты
            is_duplicate = any(
                p.name.lower() == name.lower() 
                for p in self.tournament.state.participants
            )
            
            if is_duplicate:
                skipped_names.append(f"{name} (уже зарегистрирован)")
                continue
            
            try:
                self.tournament.register_participant(name)
                registered_count += 1
            except Exception:
                skipped_names.append(f"{name} (ошибка регистрации)")
        
        message = f"Успешно зарегистрировано: {registered_count} участников"
        if skipped_names:
            message += f"\n\nПропущено ({len(skipped_names)}):\n" + "\n".join(skipped_names)
        
        return {
            "success": True,
            "registered_count": registered_count,
            "skipped_names": skipped_names,
            "message": message
        }
    
    def remove_participant(self, participant_id):
        """Удаление участника."""
        return self.tournament.remove_participant(participant_id)
    
    def clear_all_participants(self):
        """Очистка всех участников."""
        self.tournament.reset_tournament()
    
    def can_start_qualifying(self):
        """Проверка возможности начала отборочного этапа."""
        participants_count = len(self.tournament.state.participants)
        
        if participants_count < 2:
            return {
                "can_start": False,
                "message": "Для начала отбора нужно минимум 2 участника"
            }
        
        if participants_count % 2 != 0:
            return {
                "can_start": True,  # Пользователь может подтвердить
                "ask_confirmation": True,
                "message": f"Участников: {participants_count} (нечетное число).\n"
                          "Для отбора нужно четное количество участников.\n"
                          "Добавьте еще одного участника.\n\n"
                          "Продолжить?"
            }
        
        if participants_count > 32:
            return {
                "can_start": True,
                "ask_confirmation": True,
                "message": f"Максимум 32 участника. Зарегистрировано: {participants_count}\n"
                          "Лишние участники не будут допущены к отбору.\n\n"
                          "Продолжить?"
            }
        
        return {"can_start": True}
    
    def start_qualifying_stage(self):
        """Запуск отборочного этапа."""
        return self.tournament.start_qualifying()
    
    def set_tournament(self, tournament):
        """Обновление ссылки на турнир."""
        self.tournament = tournament