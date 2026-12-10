import csv
import database

FIELDS = [
    ("_id", "int"),
    ("name", "text"),
    ("attack", "int"),
    ("defense", "int"),
    ("stamina", "int"),
    ("types", "list"),
    ("rarity", "text"),
    ("charged_moves", "list"),
    ("fast_moves", "list"),
    ("candy_required", "real"),
    ("buddy_distance_km", "int"),
    ("max_cp", "int"),
    ("attack_probability", "real"),
    ("base_capture_rate", "real"),
    ("base_flee_rate", "real"),
    ("dodge_probability", "real"),
    ("max_action_frequency", "real"),
    ("min_action_frequency", "real"),
    ("found_egg", "text"),
    ("found_evolution", "text"),
    ("found_wild", "text"),
    ("found_research", "text"),
    ("found_raid", "text"),
    ("found_photobomb", "text"),
]

# handle missing values and clean data
def convert(value, kind):
    if value == "":
        return None
    if kind == "int":
        return int(value)
    if kind == "real":
        return float(value)
    if kind == "list":
        value = value.replace("[", "").replace("]", "").replace("'", "")
        if value == "":
            return []
        return [item.strip() for item in value.split(",")]
    return value

def documents(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        for record in reader:
            yield {
                name: convert(value, kind)
                for (name, kind), value in zip(FIELDS, record)
            }

def load():
    database.setup()
    database.pokemon_collection.delete_many({})
    database.pokemon_collection.insert_many(list(documents("pokemon.csv")))

if __name__ == "__main__":
    load()
    print("Pokemon:", database.pokemon_collection.count_documents({}))
