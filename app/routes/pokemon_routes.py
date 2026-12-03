import random

from flask import Blueprint, app, redirect, render_template, request, session, url_for
from app.deps import POKEMON_SERVICE
from app.util.decorator_functions import login_requerido

pokemon_bp = Blueprint("pokemon", __name__)

@pokemon_bp.route('/', methods=["GET", "POST"])
@login_requerido
def listadoPokemon():
    trainer = session.get("trainer")
    error = None

    if request.method == "POST":
        nombre_pokemon = request.form.get("pokemon", "").strip().lower()
        elegido = POKEMON_SERVICE.get_pokemon_by_name(nombre_pokemon)

        if not nombre_pokemon:
            error = "El nombre del pokemon es obligatorio."
        elif elegido is None:
            error = "Pokemon no encontrado."
        else:
            rival = random.choice([p for p in POKEMON_SERVICE.get_all_pokemons() if p.id != elegido.id])
            session["batalla"] = {
                "pokemon": elegido.id,
                "rival": rival.id,
                "ataques_pokemon": random.sample(range(len(elegido.moves)), min(4, len(elegido.moves))),
                "ataques_rival": random.sample(range(len(rival.moves)), min(4,len(rival.moves)))
            }
            return redirect(url_for('battle.battle'))

    tipo = request.args.get("tipo", "")
    media = request.args.get("media", "")

    return render_template('listado-pkm.html', pokemons=POKEMON_SERVICE.filter_pokemons(tipo, media),
                           trainer=trainer, tipos_pokemon=POKEMON_SERVICE.get_pokemon_types(),
                           tipo=tipo, media=media, error=error)
        
@pokemon_bp.route('/<int:id>')
@login_requerido
def pokemon(id):
    pokemon = POKEMON_SERVICE.get_pokemon_by_id(id)
    if pokemon is None:
        return "Pokemon no encontrado", 404
    return render_template('pokemon.html', pokemon = pokemon)