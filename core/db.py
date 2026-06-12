import pymongo

client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["cinco_household_db"]
songs_collection = db["songs"]