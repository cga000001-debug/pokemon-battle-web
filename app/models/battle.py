import random
from dataclasses import asdict, dataclass, field

from app.models.participant import Participant
from app.models.turn import Turn
from app.util.exceptions import BattleIsOver, InvalidMoveError


@dataclass
class Battle:
    participants: list[Participant]
    turns: list[Turn] = field(default_factory=list)
    winner: int | None = None

    def attack(self, move_name: str) -> None:
        if self.is_over():
            raise BattleIsOver()

        user = self.participants[0]
        move_user = next((m for m in user.moves if m.name == move_name), None)
        if move_user is None:
            raise InvalidMoveError()

        self.execute_attack(0, 1, move_user)

        if not self.is_over():
            move_rival = random.choice(self.participants[1].moves)
            self.execute_attack(1, 0, move_rival)

    def execute_attack(self, attacker_num: int, defender_num: int, move) -> None:
        defender = self.participants[defender_num]

        hit = move.accuracy is None or random.randint(1, 100) <= move.accuracy
        damage = self.calculate_damage(defender) if hit else 0
        remaining_hp = max(0, self.current_hp(defender_num) - damage)

        self.turns.append(Turn(
            number=len(self.turns) + 1,
            attacker=attacker_num,
            move=move.name,
            hit=hit,
            damage=damage,
            remaining_hp=remaining_hp,
        ))

        if remaining_hp == 0:
            self.winner = attacker_num

    @staticmethod
    def calculate_damage(defender: Participant) -> int:
        low = max(1, round(defender.max_hp * 0.15))
        high = max(low, round(defender.max_hp * 0.30))
        return random.randint(low, high)

    def current_hp(self, participant_num: int) -> int:
        for t in reversed(self.turns):
            if t.attacker != participant_num:
                return t.remaining_hp
        return self.participants[participant_num].max_hp

    def is_over(self) -> bool:
        return self.winner is not None

    def log(self) -> list[str]:
        lines = []
        for t in self.turns:
            attacker = self.participants[t.attacker]
            defender = self.participants[1 - t.attacker]
            a, d = attacker.pokemon.name, defender.pokemon.name
            if t.hit:
                lines.append(
                    f"Turno {t.number}: {a} usa {t.move} y causa {t.damage} de daño a {d}. "
                    f"A {d} le quedan {t.remaining_hp} PS."
                )
                if t.remaining_hp == 0:
                    lines.append(f"{d} se debilita.")
            else:
                lines.append(f"Turno {t.number}: {a} usa {t.move}, pero falla.")
        if self.is_over():
            lines.append(f"¡{self.participants[self.winner].trainer} gana el combate!")
        return lines

    def to_dict(self) -> dict:
        return {
            "participants": [p.to_dict() for p in self.participants],
            "turns": [asdict(t) for t in self.turns],
            "winner": self.winner,
        }