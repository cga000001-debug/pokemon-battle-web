from flask import Blueprint, app, redirect, render_template, request, session, url_for

from app.models.battle import Battle
from app.models.participant import Participant
from app.models.turn import Turn
from app.util.decorator_functions import login_requerido
from app.deps import POKEMON_SERVICE

battle_bp = Blueprint("battle", __name__)


def build_battle(battle_data, pokemon, rival):
    participant1 = Participant(session.get("trainer"), pokemon)
    participant2 = Participant('CPU', rival)
    turns = [Turn(**t) for t in battle_data.get("turns", [])]
    winner = turns[-1].attacker if turns and turns[-1].remaining_hp == 0 else None
    return Battle([participant1, participant2], turns, winner)

def battle_in_session():
    batalla = session.get("batalla")
    if not batalla:
        return None
    
    pokemon = POKEMON_SERVICE.get_pokemon_by_id(batalla["pokemon"])
    pokemon_rival = POKEMON_SERVICE.get_pokemon_by_id(batalla["rival"])
    
    if pokemon is None or pokemon_rival is None:
        session.pop("batalla", None)
        return None

    return pokemon, pokemon_rival, build_battle(batalla, pokemon, pokemon_rival)

@battle_bp.route('/', methods=["GET", "POST"])
@login_requerido    
def battle():

    battle_data, pokemon, pokemon_rival, battle = battle_in_session()
    if battle_in_session() is None:
        return redirect(url_for('pokemon.listadoPokemon'))
    
    battle_data, pokemon, pokemon_rival, battle = battle_in_session()

    if request.method == "POST":
        chosen_attack = request.form.get("ataque")
        play_turn(battle_data, battle, chosen_attack)
        

    ataques = [pokemon.moves[i] for i in battle_data["ataques"]]

    return render_template('battle.html', pokemon=pokemon,
                           pokemon_rival=pokemon_rival, ataques=ataques)


def play_turn(data, battle, attack):
    pass