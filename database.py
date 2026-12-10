import os
from pymongo import MongoClient

client = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"),
                     serverSelectionTimeoutMS=5000)
db = client[os.environ.get("DATABASE_NAME", "pokemon_go")]

pokemon_collection = db.pokemon
trainers_collection = db.trainers

# helpers to get info about Pokemon
def get_all_pokemon_names():
    names = []
    for pokemon in pokemon_collection.find().sort("name", 1):
        names.append(pokemon["name"])
    return names

def get_all_types():
    return sorted(pokemon_collection.distinct("types"))

def search_pokemon(name, pokemon_type, min_cp): #may need one for trainers section TBD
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