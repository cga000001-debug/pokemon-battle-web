import random
from dataclasses import dataclass, field

from app.models.move import Move
from app.models.pokemon import Pokemon


@dataclass
class Participant:
    trainer: str
    pokemon: Pokemon
    moves: list[Move] = field(default_factory=list)  # los 4 elegidos

    @classmethod
    def create(cls, trainer: str, pokemon: Pokemon,
               move_names: list[str] | None = None) -> "Participant":
        """Crea el participante y selecciona sus 4 movimientos."""
        if move_names:
            by_name = {m.name: m for m in pokemon.moves}
            missing = [n for n in move_names if n not in by_name]
            if missing:
                raise ValueError(f"{pokemon.name} no puede aprender: {missing}")
            chosen = [by_name[n] for n in move_names[:4]]
        else:
            chosen = random.sample(pokemon.moves, k=min(4, len(pokemon.moves)))
        return cls(trainer=trainer, pokemon=pokemon, moves=chosen)

    def stat(self, name: str) -> int:
        return next(s["value"] for s in self.pokemon.stats if s["name"] == name)

    @property
    def max_hp(self) -> int:
        return self.stat("hp") * 3  # ajusta aquí tu fórmula

    def to_dict(self) -> dict:
        p = self.pokemon
        return {
            "trainer": self.trainer,
            "pokemon": {
                "id": p.id,
                "name": p.name,
                "types": p.types,
                "stats": p.stats,
                "moves": [
                    {"name": m.name, "type": m.type, "power": m.power, "accuracy": m.accuracy}
                    for m in self.moves
                ],
                "max_hp": self.max_hp,
            },
        }