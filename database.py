import os
from pymongo import MongoClient

client = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"),
                     serverSelectionTimeoutMS=5000)
db = client[os.environ.get("DATABASE_NAME", "pokemon_go")]

pokemon_collection = db.pokemon
trainers_collection = db.trainers

TEAM_SIZE = 6

def setup():
    trainers_collection.create_index("name", unique=True)

# helpers to get info about Pokemon
def get_all_pokemon_names():
    names = []
    for pokemon in pokemon_collection.find().sort("name", 1):
        names.append(pokemon["name"])
    return names

def get_all_types():
    return sorted(pokemon_collection.distinct("types"))

def search_pokemon(name, pokemon_type, min_cp):
    query = {}
    if name.strip() != "":
        query["name"] = name.strip()
    if pokemon_type != "Any":
        query["types"] = pokemon_type
    if min_cp > 0:
        query["max_cp"] = {"$gte": min_cp}
    return list(pokemon_collection.find(query).sort("max_cp", -1).limit(50))

# chpt 17 aggregate functions  
def average_cp_by_type():
    pipeline = [
        {"$unwind": "$types"},
        {"$group": {"_id": "$types",
                    "average_cp": {"$avg": "$max_cp"},
                    "how_many": {"$sum": 1}}},
        {"$sort": {"average_cp": -1}},
    ]
    return list(pokemon_collection.aggregate(pipeline))

def most_common_moves():
    pipeline = [
        {"$unwind": "$charged_moves"},
        {"$group": {"_id": "$charged_moves", "how_many": {"$sum": 1}}},
        {"$sort": {"how_many": -1}},
    ]
    return list(pokemon_collection.aggregate(pipeline))[:10]

def get_trainer_names():
    names = []
    for trainer in trainers_collection.find().sort("name", 1):
        names.append(trainer["name"])
    return names

def add_trainer(name):
    name = name.strip()
    if name == "":
        raise ValueError("Please type atrainer name.")
    if trainers_collection.find_one({"name": name}) is not None:
        raise ValueError("There is already a yrainer with that name.")
    trainers_collection.insert_one({"name": name, "team": []})

def delete_trainer(name):
    trainer = trainers_collection.find_one({"name": name})
    if len(trainer["team"]) > 0:
        raise ValueError("You cannot delete this trainer because they have Pokemon. Please remove their Pokemon first.")
    trainers_collection.delete_one({"name": name})

def get_team(trainer_name):
    trainer = trainers_collection.find_one({"name": trainer_name})
    return list(pokemon_collection.find({"name": {"$in": trainer["team"]}}).sort("max_cp", -1))

def add_to_team(trainer_name, pokemon_name):
    trainer = trainers_collection.find_one({"name": trainer_name})
    team = trainer["team"]
    if pokemon_collection.find_one({"name": pokemon_name}) is None:
        raise ValueError("That Pokemon does not exist.")
    if pokemon_name in team:
        raise ValueError(pokemon_name + " is already on the team.")
    if len(team) >= TEAM_SIZE:
        raise ValueError("A team can only have 6 Pokmon.")
    team.append(pokemon_name)
    trainers_collection.update_one({"name": trainer_name}, {"$set": {"team": team}})

def remove_from_team(trainer_name, pokemon_name):
    trainer = trainers_collection.find_one({"name": trainer_name})
    team = trainer["team"]
    if pokemon_name in team:
        team.remove(pokemon_name)
    trainers_collection.update_one({"name": trainer_name}, {"$set": {"team": team}})

def has_name_index():
    return "name_index" in pokemon_collection.index_information()

def create_name_index():
    pokemon_collection.create_index("name", name="name_index")

def drop_name_index():
    pokemon_collection.drop_index("name_index")

def explain_name_search(name):
    result = pokemon_collection.find({"name": name}).explain()
    stats = result["executionStats"]
    return {
        "used_index": "IXSCAN" in str(result["queryPlanner"]["winningPlan"]),
        "documents_examined": stats["totalDocsExamined"],
        "documents_returned": stats["nReturned"],
    }