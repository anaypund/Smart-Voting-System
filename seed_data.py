from utils.db import get_candidates_collection, get_voters_collection, get_votes_collection
from utils.face_utils import encode_face, save_face_encoding
import os
from dotenv import load_dotenv

load_dotenv()

def seed_candidates():
    candidates_collection = get_candidates_collection()
    
    candidates_collection.delete_many({})
    
    candidates = [
        {"candidate_id": 1, "name": "Narendra Modi", "party": "Bharatiya Janata Party (BJP)"},
        {"candidate_id": 2, "name": "Barack Obama", "party": "Democratic Party"},
        {"candidate_id": 3, "name": "Candidate A", "party": "Party X"},
        {"candidate_id": 4, "name": "Candidate B", "party": "Party Y"}
    ]
    
    candidates_collection.insert_many(candidates)
    print(f"Inserted {len(candidates)} candidates")

def seed_test_voters():
    voters_collection = get_voters_collection()
    
    test_voters = [
        {
            "name": "Narendra Modi",
            "aadhar_number": "111111111111",
            "phone": "9999999991",
            "email": "modi@test.com",
            "photo_filename": "Narendra Modi_1762070639506.jpg"
        },
        {
            "name": "Barack Obama",
            "aadhar_number": "222222222222",
            "phone": "9999999992",
            "email": "obama@test.com",
            "photo_filename": "Barack Obama_1762070639506.jpg"
        }
    ]
    
    for voter in test_voters:
        existing = voters_collection.find_one({"aadhar_number": voter["aadhar_number"]})
        if existing:
            print(f"Voter {voter['name']} already exists, skipping...")
            continue
        
        photo_path = os.path.join('known_faces', voter['photo_filename'])
        
        if not os.path.exists(photo_path):
            print(f"Photo not found: {photo_path}")
            continue
        
        encoding = encode_face(photo_path)
        if encoding is None:
            print(f"Could not encode face for {voter['name']}")
            continue
        
        encoding_filename = f"{voter['aadhar_number']}.npy"
        encoding_path = os.path.join('known_faces', encoding_filename)
        save_face_encoding(encoding, encoding_path)
        
        voter_data = {
            "aadhar_number": voter["aadhar_number"],
            "name": voter["name"],
            "email": voter["email"],
            "phone": voter["phone"],
            "photo_path": photo_path,
            "face_encoding_path": encoding_path
        }
        
        voters_collection.insert_one(voter_data)
        print(f"Inserted test voter: {voter['name']}")

if __name__ == "__main__":
    print("Seeding database...")
    seed_candidates()
    seed_test_voters()
    print("Database seeded successfully!")
