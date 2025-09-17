from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from recommendation_engine import ContentRecommendationEngine
import json

app = Flask(__name__)
CORS(app)

# Initialize recommendation engine
rec_engine = ContentRecommendationEngine()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    """Get recommendations based on query and/or user preferences"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        user_id = data.get('user_id', '')
        method = data.get('method', 'hybrid')
        top_k = data.get('top_k', 10)
        
        if method == 'tfidf':
            recommendations = rec_engine.get_tfidf_recommendations(query, top_k)
        elif method == 'semantic':
            recommendations = rec_engine.get_semantic_recommendations(query, top_k)
        elif method == 'collaborative':
            recommendations = rec_engine.get_collaborative_recommendations(user_id, top_k)
        elif method == 'popular':
            recommendations = rec_engine.get_popular_recommendations(top_k)
        else:  # hybrid
            recommendations = rec_engine.get_hybrid_recommendations(query, user_id, top_k)
        
        return jsonify({
            'success': True,
            'recommendations': recommendations,
            'method': method,
            'query': query
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/content/<int:content_id>')
def get_content_details(content_id):
    """Get detailed information about specific content"""
    try:
        content = rec_engine.get_content_details(content_id)
        if content:
            return jsonify({
                'success': True,
                'content': content
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Content not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/interaction', methods=['POST'])
def add_interaction():
    """Add user interaction (view, like, etc.)"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        content_id = data.get('content_id')
        interaction_type = data.get('interaction_type')
        rating = data.get('rating')
        
        if not all([user_id, content_id, interaction_type]):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        rec_engine.add_user_interaction(user_id, content_id, interaction_type, rating)
        
        return jsonify({
            'success': True,
            'message': 'Interaction recorded'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/content/all')
def get_all_content():
    """Get all available content"""
    try:
        content = rec_engine.content_data
        return jsonify({
            'success': True,
            'content': content
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/user/<user_id>/history')
def get_user_history(user_id):
    """Get user interaction history"""
    try:
        interactions = rec_engine.db.get_user_interactions(user_id)
        return jsonify({
            'success': True,
            'interactions': interactions
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
