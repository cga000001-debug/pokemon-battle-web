from dataclasses import asdict, dataclass
import random
from app.models.participant import Participant
from app.models.turn import Turn
from app.util.exceptions import BattleIsOver, InvalidMoveError


@dataclass
class Battle():
    participants: list[Participant]
    turns: list[Turn]
    winner: int

    def attack(self, move_name):        
        if self.is_over():
            raise BattleIsOver()

        user = self.participants[0]
        move_user = next(
            (m for m in user.pokemon.moves if m.name == move_name),
            None
        )

        if move_user is None:
            raise InvalidMoveError();

        rival = self.participants[1]
        
        self.execute_attack(0,1, move_user)

        if not self.is_over():
            move_rival = random.choice(rival.moves)
            self.execute_attack(1,0, move_rival)


    def execute_attack(self, attacker_num, defender_num, move):

        defender = self.participants[defender_num]

        hit = move.accuracy is None or move.accuracy>= 0.5 
        damage = self.calculate_damage(defender, move) if hit else 0
        remaining_hp = max(0, self.current_hp(defender) - damage)

        turno = Turn(number=len(self.turns) + 1, attacker=attacker_num, move=move, hit=hit, damage=damage, remaining_hp=remaining_hp)
        self.turns.append(turno)

        if (remaining_hp == 0):
            self.winner = attacker_num

    @staticmethod
    def calculate_damage(defender, move):
        low = max(1, round(defender.max_hp * move.power / 100 * 0.15))
        high = max(low, round(defender.max_hp * move.power/ 100 * 0.30))
        return random.randint(low, high)

      
    def current_hp(self, participant_num):
        for t in reversed(self.turns):
            if t.attacker != participant_num:
                return t.remaining_hp
        return self.participants[participant_num].max_hp
    
    def is_over(self):
        return self.winner is not None

    def log(self):
        pass

    def to_dict(self):
        return {
            "participants": [ p.to_dict() for p in self.participants],
            "turns": [asdict(t) for t in self.turns],
            "winner": self.winner
        }