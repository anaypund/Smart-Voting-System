from flask import Blueprint, render_template, request, jsonify, session
from utils.db import get_voters_collection, get_votes_collection, get_candidates_collection
import face_recognition
import os
from datetime import datetime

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
        # Release camera before processing verification
        try:
            from app import reset_camera
            reset_camera()
        except:
            pass

        if 'pending_aadhar' not in session:
            return jsonify({'success': False, 'message': 'Please verify Aadhar first'}), 400

        form_data = request.form
        image_file = request.files.get('image')
        
        if not image_file:
            return jsonify({'success': False, 'message': 'Image file is required'}), 400
        
        aadhar_number = session['pending_aadhar']
        
        voters_collection = get_voters_collection()
        voter = voters_collection.find_one({'aadhar_number': aadhar_number})
        
        if not voter:
            return jsonify({'success': False, 'message': 'Voter not found'}), 404

        # Save the uploaded image temporarily
        temp_image_path = f"known_faces/temp_{aadhar_number}.jpg"
        image_file.save(temp_image_path)
        
        try:
            # Load the known face (registered photo) and get its encoding
            known_image = face_recognition.load_image_file(voter['photo_path'])
            known_encodings = face_recognition.face_encodings(known_image)
            
            if not known_encodings:
                return jsonify({'success': False, 'message': 'No face found in registered photo'}), 400
            known_encoding = known_encodings[0]
            
            # Load the captured face and get its encoding
            unknown_image = face_recognition.load_image_file(temp_image_path)
            unknown_encodings = face_recognition.face_encodings(unknown_image)
            
            if not unknown_encodings:
                return jsonify({'success': False, 'message': 'No face detected in captured image'}), 400
            unknown_encoding = unknown_encodings[0]
            
            # Compare the faces
            matches = face_recognition.compare_faces([known_encoding], unknown_encoding, tolerance=0.6)
            face_distances = face_recognition.face_distance([known_encoding], unknown_encoding)
            
            match = matches[0]
            confidence = 1 - face_distances[0]
            
            if match:
                session['verified_aadhar'] = aadhar_number
                session.pop('pending_aadhar', None)
                print(f"Face verified for Aadhar: {aadhar_number} with confidence: {confidence}")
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
                
        finally:
            # Clean up the temporary file
            if os.path.exists(temp_image_path):
                os.remove(temp_image_path)
                
    except Exception as e:
        print(f"Face verification error: {e}")
        return jsonify({'success': False, 'message': f'Verification failed: {str(e)}'}), 500
    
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
