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

def team_page():
    st.title("My Team")

    with st.sidebar:
        new_trainer = st.text_input("New trainer name")
        if st.button("Add trainer"):
            try:
                database.add_trainer(new_trainer)
                st.rerun()
            except ValueError as error:
                st.error(error)

    trainer_names = database.get_trainer_names()
    if len(trainer_names) == 0:
        st.info("Add a trainer in the sidebar to start.")
        return

    trainer = st.selectbox("Trainer", trainer_names)
    team = database.get_team(trainer)
    st.metric("Pokemon on the team", str(len(team)) + " of 6")
    st.metric("Total max CP", sum(pokemon["max_cp"] for pokemon in team))
    show_pokemon_table(team)

    new_pokemon = st.selectbox("Pick a Pokemon", database.get_all_pokemon_names())
    if st.button("Add to team"):
        try:
            database.add_to_team(trainer, new_pokemon)
            st.rerun()
        except ValueError as error:
            st.error(error)

    if len(team) > 0:
        team_names = [pokemon["name"] for pokemon in team]
        leaving = st.selectbox("Remove a Pokemon", team_names)
        if st.button("Remove from team"):
            database.remove_from_team(trainer, leaving)
            st.rerun()
    #catch deletion error
    if st.button("Delete this trainer"):
        try:
            database.delete_trainer(trainer)
            st.rerun()
        except ValueError as error:
            st.error(error)

if database.pokemon_collection.count_documents({}) == 0:
    st.warning("The database is empty. Run: python load_data.py")
    st.stop()

page = st.sidebar.radio("Page", ["Pokedex", "Analytics", "My Team"])

if page == "Pokedex":
    pokedex_page()
elif page == "Analytics":
    analytics_page()
else:
    team_page()