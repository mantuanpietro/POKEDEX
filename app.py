from flask import Flask, render_template, request, redirect, flash
import requests

app = Flask(__name__)
app.secret_key = "pokedex_secreta"

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/pokemon", methods=["POST"])
def buscar_pokemon():
    nome = request.form.get("nome").lower().strip()
    if not nome:
        return redirect("/")

    resposta = requests.get(f"https://pokeapi.co/api/v2/pokemon/{nome}")
    
    if resposta.status_code != 200:
        flash("Pokémon não encontrado!")
        return redirect("/")

    data = resposta.json()
    
    # Busca descrição e região
    species_data = requests.get(data["species"]["url"]).json()
    
    descricao = next((f["flavor_text"].replace("\n", " ") for f in species_data["flavor_text_entries"] if f["language"]["name"] == "en"), "")

    pokemon_info = {
        "id": data["id"],
        "nome": data["name"].upper(),
        "imagem": data["sprites"]["other"]["official-artwork"]["front_default"],
        "tipos": [t["type"]["name"] for t in data["types"]],
        "altura": data["height"] / 10,
        "peso": data["weight"] / 10,
        "descricao": descricao
    }

    return render_template("index.html", pokemon=pokemon_info)


@app.errorhandler(404)
def pagina_nao_encontrada(error):
    return render_template("erro404.html"), 404

if __name__ == "__main__":
    app.run(debug=True)