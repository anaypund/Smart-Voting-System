from flask import Blueprint, render_template, request, jsonify, session
from utils.db import get_voters_collection, get_votes_collection, get_candidates_collection
from utils.face_utils import load_face_encoding, compare_faces
import os
from datetime import datetime
import base64

vote_bp = Blueprint('vote', __name__)

@vote_bp.route('/vote', methods=['GET'])
def vote_page():
    return render_template('vote.html')

@vote_bp.route('/verify_aadhar', methods=['POST'])
def verify_aadhar():
    try:
        data = request.json
        aadhar_number = data.get('aadhar_number')
        
        if not aadhar_number:
            return jsonify({'success': False, 'message': 'Aadhar number is required'}), 400
        
        voters_collection = get_voters_collection()
        voter = voters_collection.find_one({'aadhar_number': aadhar_number})
        
        if not voter:
            return jsonify({'success': False, 'message': 'Aadhar number not found. Please register first.'}), 404
        
        votes_collection = get_votes_collection()
        existing_vote = votes_collection.find_one({'aadhar_number': aadhar_number})
        
        if existing_vote:
            return jsonify({'success': False, 'message': 'You have already voted!'}), 400
        
        session['pending_aadhar'] = aadhar_number
        
        return jsonify({
            'success': True,
            'message': 'Aadhar verified. Please proceed to face verification.',
            'voter_name': voter['name']
        })
    
    except Exception as e:
        print(f"Aadhar verification error: {e}")
        return jsonify({'success': False, 'message': f'Verification failed: {str(e)}'}), 500

@vote_bp.route('/verify', methods=['GET'])
def verify_page():
    if 'pending_aadhar' not in session:
        return render_template('vote.html')
    
    aadhar_number = session['pending_aadhar']
    voters_collection = get_voters_collection()
    voter = voters_collection.find_one({'aadhar_number': aadhar_number})
    
    return render_template('verify.html', voter=voter)

@vote_bp.route('/verify_face', methods=['POST'])
def verify_face():
    try:
        if 'pending_aadhar' not in session:
            return jsonify({'success': False, 'message': 'Please verify Aadhar first'}), 400
        
        data = request.json
        image_data = data.get('image_data')
        
        if not image_data:
            return jsonify({'success': False, 'message': 'Image data is required'}), 400
        
        aadhar_number = session['pending_aadhar']
        
        voters_collection = get_voters_collection()
        voter = voters_collection.find_one({'aadhar_number': aadhar_number})
        
        if not voter:
            return jsonify({'success': False, 'message': 'Voter not found'}), 404
        
        temp_image_path = f"known_faces/temp_{aadhar_number}.jpg"
        image_bytes = base64.b64decode(image_data.split(',')[1])
        with open(temp_image_path, 'wb') as f:
            f.write(image_bytes)
        
        known_encoding = load_face_encoding(voter['face_encoding_path'])
        
        if known_encoding is None:
            os.remove(temp_image_path)
            return jsonify({'success': False, 'message': 'Error loading stored face data'}), 500
        
        match, confidence = compare_faces(known_encoding, temp_image_path, tolerance=0.6)
        
        os.remove(temp_image_path)
        
        if match:
            session['verified_aadhar'] = aadhar_number
            session.pop('pending_aadhar', None)
            return jsonify({
                'success': True,
                'message': 'Face verified successfully!',
                'confidence': float(confidence),
                'redirect': '/cast_vote'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Face verification failed. Please try again.',
                'confidence': float(confidence)
            }), 400
    
    except Exception as e:
        print(f"Face verification error: {e}")
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)
        return jsonify({'success': False, 'message': f'Verification failed: {str(e)}'}), 500

@vote_bp.route('/cast_vote', methods=['GET'])
def cast_vote_page():
    if 'verified_aadhar' not in session:
        return render_template('vote.html')
    
    candidates_collection = get_candidates_collection()
    candidates = list(candidates_collection.find())
    
    voters_collection = get_voters_collection()
    voter = voters_collection.find_one({'aadhar_number': session['verified_aadhar']})
    
    return render_template('cast_vote.html', candidates=candidates, voter=voter)

@vote_bp.route('/submit_vote', methods=['POST'])
def submit_vote():
    try:
        if 'verified_aadhar' not in session:
            return jsonify({'success': False, 'message': 'Please complete verification first'}), 400
        
        data = request.json
        candidate_id = data.get('candidate_id')
        
        if not candidate_id:
            return jsonify({'success': False, 'message': 'Please select a candidate'}), 400
        
        aadhar_number = session['verified_aadhar']
        
        votes_collection = get_votes_collection()
        existing_vote = votes_collection.find_one({'aadhar_number': aadhar_number})
        
        if existing_vote:
            return jsonify({'success': False, 'message': 'You have already voted!'}), 400
        
        vote_data = {
            'aadhar_number': aadhar_number,
            'candidate_id': int(candidate_id),
            'timestamp': datetime.utcnow()
        }
        
        votes_collection.insert_one(vote_data)
        
        session.pop('verified_aadhar', None)
        
        return jsonify({'success': True, 'message': 'Your vote has been recorded successfully! Thank you for voting.'})
    
    except Exception as e:
        print(f"Vote submission error: {e}")
        return jsonify({'success': False, 'message': f'Vote submission failed: {str(e)}'}), 500
