from pymongo import MongoClient
import os

MONGODB_URI = "mongodb+srv://admin:R22hArmGHlKxSNy1@cluster0.xzzmjmu.mongodb.net/?appName=Cluster0"
DATABASE_NAME = "smart_voting_system"

from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI", MONGODB_URI)

client = None
db = None

def get_db():
    global client, db
    if db is None:
        client = MongoClient(MONGODB_URI)
        db = client[DATABASE_NAME]
    return db

def get_voters_collection():
    db = get_db()
    return db['voters']

def get_candidates_collection():
    try:
        print("Getting candidates collection")
        db = get_db()
        print(db)
        print("Getting candidates collection", db['candidates'])
        return db['candidates']
    except Exception as e:
        print(f"Error getting candidates collection: {e}")
        return None

def get_votes_collection():
    db = get_db()
    return db['votes']

def close_connection():
    global client
    if client:
        client.close()
