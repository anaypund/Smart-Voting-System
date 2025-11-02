from pymongo import MongoClient
import os
import certifi

MONGODB_URI = os.environ.get('MONGODB_URI', '')
DATABASE_NAME = "smart_voting_system"

client = None
db = None

def get_db():
    global client, db
    if db is None:
        client = MongoClient(MONGODB_URI, tlsCAFile=certifi.where())
        db = client[DATABASE_NAME]
    return db

def get_voters_collection():
    db = get_db()
    return db['voters']

def get_candidates_collection():
    db = get_db()
    return db['candidates']

def get_votes_collection():
    db = get_db()
    return db['votes']

def close_connection():
    global client
    if client:
        client.close()
