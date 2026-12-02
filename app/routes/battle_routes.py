from flask import Blueprint, app, redirect, render_template, session, url_for

from app.util.decorator_functions import login_requerido
from app.deps import POKEMON_SERVICE

battle_bp = Blueprint("battle", __name__)

def battle_in_session():
    batalla = session.get("batalla")
    if not batalla:
        return None
    
    pokemon = POKEMON_SERVICE.get_pokemon_by_id(batalla["pokemon"])
    pokemon_rival = POKEMON_SERVICE.get_pokemon_by_id(batalla["rival"])
    
    if pokemon is None or pokemon_rival is None:
        session.pop("batalla", None)
        return None

    return batalla

@battle_bp.route('/', methods=["GET", "POST"])
@login_requerido    
def battle():

    battle_data = battle_in_session()
    if battle_data is None:
        return redirect(url_for('pokemon.listadoPokemon'))

    ataques = [battle_data.moves[i] for i in batalla["ataques"]]

    return render_template('battle.html', pokemon=pokemon,
                           pokemon_rival=pokemon_rival, ataques=ataques)