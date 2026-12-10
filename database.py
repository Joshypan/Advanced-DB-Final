import os
from pymongo import MongoClient

client = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"),
                     serverSelectionTimeoutMS=5000)
db = client[os.environ.get("DATABASE_NAME", "pokemon_go")]

pokemon_collection = db.pokemon
trainers_collection = db.trainers