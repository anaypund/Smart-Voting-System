from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, make_response
from utils.db import get_voters_collection, get_votes_collection, get_candidates_collection
import csv
import os
from io import StringIO

admin_bp = Blueprint('admin', __name__)

ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

@admin_bp.route('/admin', methods=['GET'])
def admin_page():
    if not session.get('admin_logged_in'):
        return render_template('admin_login.html')
    
    voters_collection = get_voters_collection()
    votes_collection = get_votes_collection()
    candidates_collection = get_candidates_collection()
    
    total_voters = voters_collection.count_documents({})
    total_votes = votes_collection.count_documents({})
    
    candidates = list(candidates_collection.find())
    
    vote_counts = {}
    for candidate in candidates:
        vote_count = votes_collection.count_documents({'candidate_id': candidate['candidate_id']})
        vote_counts[candidate['candidate_id']] = {
            'name': candidate['name'],
            'party': candidate['party'],
            'count': vote_count
        }
    
    return render_template('admin.html',
                         total_voters=total_voters,
                         total_votes=total_votes,
                         vote_counts=vote_counts,
                         candidates=candidates)

@admin_bp.route('/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@admin_bp.route('/admin/logout', methods=['POST'])
def admin_logout():
    session.pop('admin_logged_in', None)
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@admin_bp.route('/admin/export', methods=['GET'])
def export_results():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_page'))
    
    try:
        votes_collection = get_votes_collection()
        candidates_collection = get_candidates_collection()
        
        candidates = list(candidates_collection.find())
        
        output = StringIO()
        writer = csv.writer(output)
        
        writer.writerow(['Candidate ID', 'Candidate Name', 'Party', 'Vote Count'])
        
        for candidate in candidates:
            vote_count = votes_collection.count_documents({'candidate_id': candidate['candidate_id']})
            writer.writerow([
                candidate['candidate_id'],
                candidate['name'],
                candidate['party'],
                vote_count
            ])
        
        output.seek(0)
        
        response = make_response(output.getvalue())
        response.headers['Content-Disposition'] = 'attachment; filename=election_results.csv'
        response.headers['Content-Type'] = 'text/csv'
        
        return response
    
    except Exception as e:
        return str(e), 500

@admin_bp.route('/admin/stats', methods=['GET'])
def get_stats():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    try:
        voters_collection = get_voters_collection()
        votes_collection = get_votes_collection()
        candidates_collection = get_candidates_collection()
        
        total_voters = voters_collection.count_documents({})
        total_votes = votes_collection.count_documents({})
        
        candidates = list(candidates_collection.find())
        
        chart_data = {
            'labels': [],
            'data': []
        }
        
        for candidate in candidates:
            vote_count = votes_collection.count_documents({'candidate_id': candidate['candidate_id']})
            chart_data['labels'].append(candidate['name'])
            chart_data['data'].append(vote_count)
        
        return jsonify({
            'success': True,
            'total_voters': total_voters,
            'total_votes': total_votes,
            'chart_data': chart_data
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
