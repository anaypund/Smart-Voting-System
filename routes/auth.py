from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from utils.db import get_voters_collection
from utils.face_utils import encode_face, save_face_encoding
import os
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET'])
def register_page():
    return render_template('register.html')

@auth_bp.route('/register', methods=['POST'])
def register_voter():
    try:
        data = request.json
        name = data.get('name')
        epic_number = data.get('epic_number')
        aadhar_number = data.get('aadhar_number', '')
        phone = data.get('phone')
        email = data.get('email')
        image_data = data.get('image_data')
        
        if not all([name, epic_number, phone, email, image_data]):
            return jsonify({'success': False, 'message': 'All required fields must be filled'}), 400
        
        voters_collection = get_voters_collection()
        
        existing_voter = voters_collection.find_one({'epic_number': epic_number})
        if existing_voter:
            return jsonify({'success': False, 'message': 'Voter ID/EPIC already registered'}), 400
        
        # Validate image data
        if not image_data.startswith('data:image'):
            return jsonify({'success': False, 'message': 'Invalid image format'}), 400
        
        photo_filename = f"{epic_number}.jpg"
        photo_path = os.path.join('known_faces', photo_filename)
        
        import base64
        try:
            # Extract base64 data more robustly
            image_bytes = base64.b64decode(image_data.split(',')[1])
            
            # Validate minimum image size (at least 5KB for a valid face photo)
            if len(image_bytes) < 5000:
                return jsonify({'success': False, 'message': 'Image quality too low. Please try again with better lighting.'}), 400
            
            with open(photo_path, 'wb') as f:
                f.write(image_bytes)
        except (IndexError, ValueError) as e:
            return jsonify({'success': False, 'message': 'Invalid image encoding'}), 400
        
        # Validate and encode face
        face_encoding = encode_face(photo_path)
        if face_encoding is None:
            os.remove(photo_path)
            return jsonify({'success': False, 'message': 'No face detected in the image. Please ensure your face is clearly visible and try again.'}), 400
        
        encoding_filename = f"{epic_number}.npy"
        encoding_path = os.path.join('known_faces', encoding_filename)
        save_face_encoding(face_encoding, encoding_path)
        
        voter_data = {
            'epic_number': epic_number,
            'aadhar_number': aadhar_number,
            'name': name,
            'email': email,
            'phone': phone,
            'photo_path': photo_path,
            'face_encoding_path': encoding_path,
            'registered_at': datetime.utcnow()
        }
        
        voters_collection.insert_one(voter_data)
        
        return jsonify({'success': True, 'message': 'Registration successful! You can now vote.'})
    
    except Exception as e:
        print(f"Registration error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Registration failed: {str(e)}'}), 500
