import streamlit as st
import database

st.set_page_config(page_title="Pokemon GO", layout="wide")

def show_pokemon_table(pokemon_list):
    rows = []
    for pokemon in pokemon_list:
        rows.append({
            "Name": pokemon["name"],
            "Types": ", ".join(pokemon["types"]),
            "Rarity": pokemon["rarity"],
            "Max CP": pokemon["max_cp"],
            "Attack": pokemon["attack"],
            "Defense": pokemon["defense"],
            "Stamina": pokemon["stamina"],
        })
    st.dataframe(rows, hide_index=True)

# Components and widgets for streamlit page
def pokedex_page():
    st.title("The Pokedex")
    name = st.text_input("EXACT name (leave blank for all)")
    pokemon_type = st.selectbox("Type", ["Any"] + database.get_all_types())
    min_cp = st.number_input("Minimum max Combat Points(CP)", min_value=0, max_value=10000, step=100)
    results = database.search_pokemon(name, pokemon_type, min_cp)
    st.write("Showing " + str(len(results)) + " Pokemon, strongest first (up to 50).")
    show_pokemon_table(results)

if database.pokemon_collection.count_documents({}) == 0:
    st.warning("The database is empty. Run: python load_data.py")
    st.stop()

pokedex_page()