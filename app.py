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

# Components and widgets for pokedex page
def pokedex_page():
    st.title("The Pokedex")
    name = st.text_input("EXACT name (leave blank for all)")
    pokemon_type = st.selectbox("Type", ["Any"] + database.get_all_types())
    min_cp = st.number_input("Minimum max Combat Points(CP)", min_value=0, max_value=10000, step=100)
    results = database.search_pokemon(name, pokemon_type, min_cp)
    st.write("Showing " + str(len(results)) + " Pokemon, strongest first (up to 50).")
    show_pokemon_table(results)

# Components and widgets for analytics page
def analytics_page():
    st.title("Analytics")
    st.subheader("Average max CP for each type")
    rows = []
    for result in database.average_cp_by_type():
        rows.append({"Type": result["_id"],
                     "Average max CP": round(result["average_cp"]),
                     "Number of Pokemon": result["how_many"]})
    st.bar_chart(rows, x="Type", y="Average max CP")
    st.dataframe(rows, hide_index=True)
    st.subheader("10 most common charged moves")
    rows = []
    for result in database.most_common_moves():
        rows.append({"Move": result["_id"], "Number of Pokemon": result["how_many"]})
    st.bar_chart(rows, x="Move", y="Number of Pokemon")

if database.pokemon_collection.count_documents({}) == 0:
    st.warning("The database is empty. Run: python load_data.py")
    st.stop()

page = st.sidebar.radio("Page", ["Pokedex", "Analytics"])

if page == "Pokedex":
    pokedex_page()
else:
    analytics_page()