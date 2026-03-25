from flask import (Blueprint, render_template, request, jsonify,
                   session, redirect, url_for, send_file)
from utils.db import get_votes_collection, get_candidates_collection
from utils.voter_list import find_voter, get_voter_list_path
from utils.email_otp import generate_otp, store_otp, send_otp_email, verify_otp
import os
import base64
from datetime import datetime

vote_bp = Blueprint('vote', __name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ─────────────────────────────────────────────────────────
# STEP 1 – Voter eligibility check (Aadhaar / PAN)
# ─────────────────────────────────────────────────────────

@vote_bp.route('/vote', methods=['GET'])
def vote_page():
    return render_template('vote.html')


@vote_bp.route('/verify_voter', methods=['POST'])
def verify_voter():
    """Check if the identifier exists in the voter list CSV."""
    try:
        data = request.json
        identifier = (data.get('identifier') or '').strip()

        if not identifier:
            return jsonify({'success': False,
                            'message': 'Please enter your Aadhaar or PAN number.'}), 400

        voter = find_voter(identifier)

        if not voter:
            return jsonify({
                'success': False,
                'message': ('❌ Your details were not found in the Voter List. '
                            'Please contact the Election Office to get your name added.')
            }), 404

        # Check if already voted
        votes_collection = get_votes_collection()
        aadhar = voter.get('aadhar_number', '')
        if votes_collection.find_one({'aadhar_number': aadhar}):
            return jsonify({'success': False,
                            'message': '⚠️ You have already cast your vote!'}), 400

        # Store voter info in session (pre-OTP)
        session['pre_otp_voter'] = voter
        session['pre_otp_identifier'] = identifier

        return jsonify({
            'success': True,
            'voter': {
                'name':    voter.get('name'),
                'email':   voter.get('email'),
                'phone':   voter.get('phone'),
                'aadhar':  voter.get('aadhar_number'),
                'pan':     voter.get('pan_number'),
                'age':     voter.get('age'),
                'address': voter.get('address'),
            }
        })

    except Exception as e:
        print(f"Voter verification error: {e}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ─────────────────────────────────────────────────────────
# STEP 2 – Send OTP
# ─────────────────────────────────────────────────────────

@vote_bp.route('/send_otp', methods=['POST'])
def send_otp():
    """Generate and email OTP to the voter's registered email."""
    try:
        voter = session.get('pre_otp_voter')
        if not voter:
            return jsonify({'success': False,
                            'message': 'Session expired. Please start again.'}), 400

        email = voter.get('email', '').strip()
        if not email:
            return jsonify({'success': False,
                            'message': 'No email found for this voter.'}), 400

        otp = generate_otp()
        store_otp(email, otp)
        success, msg = send_otp_email(email, otp, voter.get('name', ''))

        if not success:
            return jsonify({'success': False, 'message': msg}), 500

        # Mask email for display
        parts = email.split('@')
        masked = parts[0][:2] + '****@' + parts[1] if len(parts) == 2 else email

        return jsonify({'success': True,
                        'message': f'OTP sent to {masked}',
                        'masked_email': masked})

    except Exception as e:
        print(f"Send OTP error: {e}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ─────────────────────────────────────────────────────────
# STEP 3 – Verify OTP
# ─────────────────────────────────────────────────────────

@vote_bp.route('/verify_otp', methods=['POST'])
def verify_otp_route():
    try:
        voter = session.get('pre_otp_voter')
        if not voter:
            return jsonify({'success': False,
                            'message': 'Session expired. Please start again.'}), 400

        data = request.json
        otp_input = data.get('otp', '').strip()

        email = voter.get('email', '').strip()
        success, msg = verify_otp(email, otp_input)

        if not success:
            return jsonify({'success': False, 'message': msg}), 400

        # OTP verified – promote to face-verify stage
        session['pending_aadhar'] = voter.get('aadhar_number')
        session['verified_voter'] = voter   # carry full voter details
        # Clean up pre-OTP session keys
        session.pop('pre_otp_voter', None)
        session.pop('pre_otp_identifier', None)

        return jsonify({'success': True,
                        'message': '✅ OTP verified! Proceeding to face verification.',
                        'redirect': '/verify'})

    except Exception as e:
        print(f"OTP verification error: {e}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ─────────────────────────────────────────────────────────
# STEP 4 – Face verification page
# ─────────────────────────────────────────────────────────

@vote_bp.route('/verify', methods=['GET'])
def verify_page():
    if 'pending_aadhar' not in session:
        return redirect(url_for('vote.vote_page'))

    aadhar_number = session['pending_aadhar']
    voter = session.get('verified_voter') or {}
    return render_template('verify.html', voter=voter)


@vote_bp.route('/verify_face', methods=['POST'])
def verify_face():
    try:
        try:
            from app import reset_camera
            reset_camera()
        except Exception:
            pass

        if 'pending_aadhar' not in session:
            return jsonify({'success': False,
                            'message': 'Please verify Aadhaar/OTP first'}), 400

        image_file = request.files.get('image')
        if not image_file:
            return jsonify({'success': False, 'message': 'Image file is required'}), 400

        aadhar_number = session['pending_aadhar']
        voter = session.get('verified_voter', {})

        import face_recognition

        # Try to load known face from known_faces folder (registered photo)
        known_photo_path = os.path.join('known_faces', f'{aadhar_number}.jpg')

        # Save uploaded image temporarily
        temp_path = f'known_faces/temp_{aadhar_number}.jpg'
        image_file.save(temp_path)

        try:
            if not os.path.exists(known_photo_path):
                # No registered photo – skip face check and allow through
                session['verified_aadhar'] = aadhar_number
                session.pop('pending_aadhar', None)
                return jsonify({'success': True,
                                'message': 'Verified (no face photo on record).',
                                'confidence': 1.0,
                                'redirect': '/cast_vote'})

            known_image = face_recognition.load_image_file(known_photo_path)
            known_encodings = face_recognition.face_encodings(known_image)
            if not known_encodings:
                return jsonify({'success': False,
                                'message': 'No face found in registered photo'}), 400

            unknown_image = face_recognition.load_image_file(temp_path)
            unknown_encodings = face_recognition.face_encodings(unknown_image)
            if not unknown_encodings:
                return jsonify({'success': False,
                                'message': 'No face detected in captured image'}), 400

            matches = face_recognition.compare_faces(
                [known_encodings[0]], unknown_encodings[0], tolerance=0.6)
            face_distances = face_recognition.face_distance(
                [known_encodings[0]], unknown_encodings[0])
            confidence = float(1 - face_distances[0])

            if matches[0]:
                session['verified_aadhar'] = aadhar_number
                session.pop('pending_aadhar', None)
                return jsonify({'success': True,
                                'message': 'Face verified successfully!',
                                'confidence': confidence,
                                'redirect': '/cast_vote'})
            else:
                return jsonify({'success': False,
                                'message': 'Face verification failed. Please try again.',
                                'confidence': confidence}), 400
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    except Exception as e:
        print(f"Face verification error: {e}")
        return jsonify({'success': False, 'message': f'Verification failed: {str(e)}'}), 500


# ─────────────────────────────────────────────────────────
# STEP 5 – Cast vote page + document upload popup
# ─────────────────────────────────────────────────────────

@vote_bp.route('/cast_vote', methods=['GET'])
def cast_vote_page():
    if 'verified_aadhar' not in session:
        return redirect(url_for('vote.vote_page'))

    candidates_collection = get_candidates_collection()
    candidates = list(candidates_collection.find())

    voter = session.get('verified_voter', {})

    return render_template('cast_vote.html', candidates=candidates, voter=voter)


@vote_bp.route('/upload_document', methods=['POST'])
def upload_document():
    """Handle Aadhaar/PAN card image upload before voting."""
    try:
        if 'verified_aadhar' not in session:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 401

        aadhar_number = session['verified_aadhar']
        doc_type = request.form.get('doc_type', 'unknown')   # 'aadhar' or 'pan'
        doc_file = request.files.get('document')

        if not doc_file:
            return jsonify({'success': False, 'message': 'No document file received'}), 400

        allowed_extensions = {'.jpg', '.jpeg', '.png', '.pdf'}
        ext = os.path.splitext(doc_file.filename)[1].lower()
        if ext not in allowed_extensions:
            return jsonify({'success': False,
                            'message': 'Only JPG, PNG, or PDF files are allowed.'}), 400

        filename = f'{aadhar_number}_{doc_type}{ext}'
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        doc_file.save(save_path)

        session['document_uploaded'] = True

        return jsonify({'success': True,
                        'message': f'Document uploaded successfully. You may now cast your vote.'})

    except Exception as e:
        print(f"Document upload error: {e}")
        return jsonify({'success': False, 'message': f'Upload failed: {str(e)}'}), 500


@vote_bp.route('/submit_vote', methods=['POST'])
def submit_vote():
    try:
        if 'verified_aadhar' not in session:
            return jsonify({'success': False,
                            'message': 'Please complete verification first'}), 400

        data = request.json
        candidate_id = data.get('candidate_id')

        if not candidate_id:
            return jsonify({'success': False,
                            'message': 'Please select a candidate'}), 400

        aadhar_number = session['verified_aadhar']

        votes_collection = get_votes_collection()
        if votes_collection.find_one({'aadhar_number': aadhar_number}):
            return jsonify({'success': False,
                            'message': 'You have already voted!'}), 400

        vote_data = {
            'aadhar_number': aadhar_number,
            'candidate_id': int(candidate_id),
            'timestamp': datetime.utcnow()
        }
        votes_collection.insert_one(vote_data)

        session.pop('verified_aadhar', None)
        session.pop('verified_voter', None)
        session.pop('document_uploaded', None)

        return jsonify({'success': True,
                        'message': 'Your vote has been recorded successfully! Thank you for voting.'})

    except Exception as e:
        print(f"Vote submission error: {e}")
        return jsonify({'success': False,
                        'message': f'Vote submission failed: {str(e)}'}), 500


# ─────────────────────────────────────────────────────────
# Voter list PDF download (public)
# ─────────────────────────────────────────────────────────

@vote_bp.route('/voter_list/download')
def download_voter_list():
    """Allow anyone to download the voter list as PDF (via CSV→PDF conversion) or CSV."""
    fmt = request.args.get('format', 'pdf')
    csv_path = get_voter_list_path()

    if fmt == 'csv':
        return send_file(csv_path,
                         mimetype='text/csv',
                         as_attachment=True,
                         download_name='voter_list.csv')

    # Generate a simple PDF using reportlab (if available) or fallback to CSV
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        import csv
        import io

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                                leftMargin=30, rightMargin=30,
                                topMargin=40, bottomMargin=30)

        styles = getSampleStyleSheet()
        elements = []

        title = Paragraph('<b>Official Voter List – Smart Voting System</b>', styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 14))

        with open(csv_path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

        if rows:
            table = Table(rows, repeatRows=1)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a3c5e')),
                ('TEXTCOLOR',  (0, 0), (-1, 0), colors.white),
                ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE',   (0, 0), (-1, 0), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eaf3fb')]),
                ('FONTSIZE',   (0, 1), (-1, -1), 9),
                ('GRID',       (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                ('ALIGN',      (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING',    (0, 0), (-1, -1), 6),
            ]))
            elements.append(table)

        doc.build(elements)
        buffer.seek(0)

        return send_file(buffer,
                         mimetype='application/pdf',
                         as_attachment=True,
                         download_name='voter_list.pdf')

    except ImportError:
        # reportlab not installed – fall back to CSV download
        return send_file(csv_path,
                         mimetype='text/csv',
                         as_attachment=True,
                         download_name='voter_list.csv')
    except Exception as e:
        return f'Error generating PDF: {str(e)}', 500


@vote_bp.route('/voter_list')
def voter_list_page():
    """Public page showing the voter list."""
    from utils.voter_list import load_voter_list
    voters = load_voter_list()
    return render_template('voter_list.html', voters=voters)
