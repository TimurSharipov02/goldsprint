"""
Модели данных для турнира Gold Sprint.
"""
import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Tuple, Dict
from enum import Enum
import uuid
from datetime import datetime


class RaceStage(Enum):
    """Этапы турнира."""
    REGISTRATION = "registration"
    QUALIFYING = "qualifying"
    PLAYOFF = "playoff"
    FINISHED = "finished"


@dataclass
class Participant:
    """Участник турнира."""
    id: str
    name: str
    # Примечание: датчик не привязан на этапе регистрации
    
    def to_dict(self):
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data):
        return cls(**data)


@dataclass
class QualifyingResult:
    """Результат участника в отборочном этапе."""
    participant_id: str
    distance_m: float  # пройденная дистанция в метрах
    race_time: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data):
        return cls(**data)


@dataclass
class RacePair:
    """Пара участников в заезде (для сетки плей-офф или отбора)."""
    id: str
    participant1_id: Optional[str]  # None если участник еще не определен
    participant2_id: Optional[str]
    winner_id: Optional[str] = None  # ID победителя (если заезд завершен)
    distance1: float = 0.0  # дистанция первого участника
    distance2: float = 0.0  # дистанция второго участника
    
    def is_completed(self):
        return self.winner_id is not None
    
    def to_dict(self):
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data):
        return cls(**data)


@dataclass
class TournamentBracket:
    """Турнирная сетка плей-офф."""
    round_of_16: List[RacePair] = field(default_factory=list)  # 1/8 финала
    quarterfinals: List[RacePair] = field(default_factory=list)  # 1/4
    semifinals: List[RacePair] = field(default_factory=list)  # 1/2
    final: Optional[RacePair] = None  # финал
    
    def get_current_round(self) -> List[RacePair]:
        """Возвращает пары текущего раунда."""
        if not self.final:
            return self.round_of_16
        if self.final and not self.final.is_completed():
            return [self.final]
        # Все завершено
        return []
    
    def to_dict(self):
        return {
            'round_of_16': [pair.to_dict() for pair in self.round_of_16],
            'quarterfinals': [pair.to_dict() for pair in self.quarterfinals],
            'semifinals': [pair.to_dict() for pair in self.semifinals],
            'final': self.final.to_dict() if self.final else None
        }
    
    @classmethod
    def from_dict(cls, data):
        bracket = cls()
        if 'round_of_16' in data:
            bracket.round_of_16 = [RacePair.from_dict(p) for p in data['round_of_16']]
        if 'quarterfinals' in data:
            bracket.quarterfinals = [RacePair.from_dict(p) for p in data['quarterfinals']]
        if 'semifinals' in data:
            bracket.semifinals = [RacePair.from_dict(p) for p in data['semifinals']]
        if data.get('final'):
            bracket.final = RacePair.from_dict(data['final'])
        return bracket


@dataclass
class TournamentState:
    """Полное состояние турнира для сохранения/загрузки."""
    participants: List[Participant] = field(default_factory=list)
    qualifying_results: List[QualifyingResult] = field(default_factory=list)
    bracket: TournamentBracket = field(default_factory=TournamentBracket)
    current_stage: RaceStage = RaceStage.REGISTRATION
    settings: Dict = field(default_factory=lambda: {
        'race_duration_sec': 40,
        'default_wheel_circumference_m': 2.1
    })
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_modified: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def update_modified(self):
        self.last_modified = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'participants': [p.to_dict() for p in self.participants],
            'qualifying_results': [qr.to_dict() for qr in self.qualifying_results],
            'bracket': self.bracket.to_dict(),
            'current_stage': self.current_stage.value,
            'settings': self.settings,
            'created_at': self.created_at,
            'last_modified': self.last_modified
        }
    
    @classmethod
    def from_dict(cls, data):
        state = cls()
        state.participants = [Participant.from_dict(p) for p in data.get('participants', [])]
        state.qualifying_results = [QualifyingResult.from_dict(qr) for qr in data.get('qualifying_results', [])]
        state.bracket = TournamentBracket.from_dict(data.get('bracket', {}))
        state.current_stage = RaceStage(data.get('current_stage', 'registration'))
        state.settings = data.get('settings', {})
        state.created_at = data.get('created_at', datetime.now().isoformat())
        state.last_modified = data.get('last_modified', datetime.now().isoformat())
        return state