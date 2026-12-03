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
    battle = session.get("batalla")
    if not battle:
        return None
    
    pokemon = POKEMON_SERVICE.get_pokemon_by_id(battle["pokemon"])
    pokemon_rival = POKEMON_SERVICE.get_pokemon_by_id(battle["rival"])
    
    if pokemon is None or pokemon_rival is None:
        session.pop("batalla", None)
        return None

    pokemon.moves = [pokemon.moves[i] for i in battle["ataques_pokemon"]]

    pokemon_rival.moves = [pokemon_rival.moves[i] for i in battle["ataques_rival"]]

    return pokemon, pokemon_rival, build_battle(battle, pokemon, pokemon_rival)

@battle_bp.route('/', methods=["GET", "POST"])
@login_requerido    
def battle():

    battle_data = battle_in_session()
    if battle_data is None:
        return redirect(url_for('pokemon.listadoPokemon'))
    
    pokemon, pokemon_rival, battle = battle_data

    if request.method == "POST":
        chosen_attack = request.form.get("ataque")
        play_turn(battle, chosen_attack)
        

    ataques = [move for move in battle.participants[0].pokemon.moves]

    return render_template('battle.html', pokemon=pokemon,
                           pokemon_rival=pokemon_rival, ataques=ataques, battle=battle)


def play_turn(battle, move):
    battle.attack(move)