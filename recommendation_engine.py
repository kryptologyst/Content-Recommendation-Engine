import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import faiss
from typing import List, Dict, Tuple, Optional
from database import ContentDatabase
import pickle
import os

class ContentRecommendationEngine:
    def __init__(self, db_path: str = "content_recommendations.db"):
        self.db = ContentDatabase(db_path)
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.sentence_model = None
        self.sentence_embeddings = None
        self.faiss_index = None
        self.content_data = None
        
        # Initialize models
        self._load_or_create_models()
    
    def _load_or_create_models(self):
        """Load existing models or create new ones"""
        try:
            # Try to load existing models
            if os.path.exists('models/tfidf_vectorizer.pkl'):
                with open('models/tfidf_vectorizer.pkl', 'rb') as f:
                    self.tfidf_vectorizer = pickle.load(f)
                with open('models/tfidf_matrix.pkl', 'rb') as f:
                    self.tfidf_matrix = pickle.load(f)
            
            if os.path.exists('models/sentence_embeddings.npy'):
                self.sentence_embeddings = np.load('models/sentence_embeddings.npy')
                self.faiss_index = faiss.read_index('models/faiss_index.index')
            
            if os.path.exists('models/sentence_model.pkl'):
                with open('models/sentence_model.pkl', 'rb') as f:
                    self.sentence_model = pickle.load(f)
            else:
                self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        except Exception as e:
            print(f"Error loading models: {e}")
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Always refresh content data and rebuild if needed
        self._build_models()
    
    def _build_models(self):
        """Build or rebuild recommendation models"""
        print("Building recommendation models...")
        
        # Get content data
        self.content_data = self.db.get_all_content()
        
        if not self.content_data:
            print("No content data available")
            return
        
        # Prepare text data
        texts = []
        for content in self.content_data:
            combined_text = f"{content['title']} {content['description']} {content['category']} {content['tags']}"
            texts.append(combined_text)
        
        # Build TF-IDF model
        self.tfidf_vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=5000,
            ngram_range=(1, 2)
        )
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
        
        # Build Sentence Transformer model
        if self.sentence_model is None:
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        self.sentence_embeddings = self.sentence_model.encode(texts)
        
        # Build FAISS index for fast similarity search
        dimension = self.sentence_embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(self.sentence_embeddings)
        self.faiss_index.add(self.sentence_embeddings.astype('float32'))
        
        # Save models
        self._save_models()
        print("Models built successfully!")
    
    def _save_models(self):
        """Save models to disk"""
        os.makedirs('models', exist_ok=True)
        
        # Save TF-IDF models
        with open('models/tfidf_vectorizer.pkl', 'wb') as f:
            pickle.dump(self.tfidf_vectorizer, f)
        with open('models/tfidf_matrix.pkl', 'wb') as f:
            pickle.dump(self.tfidf_matrix, f)
        
        # Save sentence transformer models
        np.save('models/sentence_embeddings.npy', self.sentence_embeddings)
        faiss.write_index(self.faiss_index, 'models/faiss_index.index')
        
        with open('models/sentence_model.pkl', 'wb') as f:
            pickle.dump(self.sentence_model, f)
    
    def get_tfidf_recommendations(self, query: str, top_k: int = 5) -> List[Dict]:
        """Get recommendations using TF-IDF and cosine similarity"""
        if self.tfidf_vectorizer is None or self.tfidf_matrix is None:
            return []
        
        # Transform query
        query_vector = self.tfidf_vectorizer.transform([query])
        
        # Calculate similarities
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Get top recommendations
        top_indices = similarities.argsort()[::-1][:top_k]
        
        recommendations = []
        for idx in top_indices:
            if similarities[idx] > 0:  # Only include relevant results
                content = self.content_data[idx].copy()
                content['similarity_score'] = float(similarities[idx])
                content['method'] = 'tfidf'
                recommendations.append(content)
        
        return recommendations
    
    def get_semantic_recommendations(self, query: str, top_k: int = 5) -> List[Dict]:
        """Get recommendations using sentence transformers and FAISS"""
        if self.sentence_model is None or self.faiss_index is None:
            return []
        
        # Encode query
        query_embedding = self.sentence_model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search using FAISS
        similarities, indices = self.faiss_index.search(query_embedding.astype('float32'), top_k)
        
        recommendations = []
        for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
            if similarity > 0.1:  # Threshold for relevance
                content = self.content_data[idx].copy()
                content['similarity_score'] = float(similarity)
                content['method'] = 'semantic'
                recommendations.append(content)
        
        return recommendations
    
    def get_collaborative_recommendations(self, user_id: str, top_k: int = 5) -> List[Dict]:
        """Get recommendations based on user interactions (collaborative filtering)"""
        user_interactions = self.db.get_user_interactions(user_id)
        
        if not user_interactions:
            # Return popular content for new users
            return self.get_popular_recommendations(top_k)
        
        # Get user's preferred categories and tags
        user_categories = set()
        user_tags = set()
        liked_content_ids = set()
        
        for interaction in user_interactions:
            if interaction['interaction_type'] in ['like', 'view']:
                user_categories.add(interaction['category'])
                if interaction['tags']:
                    user_tags.update(interaction['tags'].split(','))
                if interaction['interaction_type'] == 'like':
                    liked_content_ids.add(interaction['content_id'])
        
        # Score content based on user preferences
        recommendations = []
        for content in self.content_data:
            if content['id'] in liked_content_ids:
                continue  # Skip already liked content
            
            score = 0
            
            # Category match
            if content['category'] in user_categories:
                score += 0.5
            
            # Tag matches
            if content['tags']:
                content_tags = set(content['tags'].split(','))
                tag_overlap = len(user_tags.intersection(content_tags))
                score += tag_overlap * 0.2
            
            # Popularity boost
            score += min(content['view_count'] / 1000, 0.3)
            score += min(content['rating'] / 5, 0.2)
            
            if score > 0:
                content_copy = content.copy()
                content_copy['similarity_score'] = score
                content_copy['method'] = 'collaborative'
                recommendations.append(content_copy)
        
        # Sort by score and return top k
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        return recommendations[:top_k]
    
    def get_popular_recommendations(self, top_k: int = 5) -> List[Dict]:
        """Get popular content recommendations"""
        recommendations = []
        for content in self.content_data:
            # Calculate popularity score
            popularity_score = (content['view_count'] * 0.7 + content['rating'] * 20) / 100
            content_copy = content.copy()
            content_copy['similarity_score'] = popularity_score
            content_copy['method'] = 'popular'
            recommendations.append(content_copy)
        
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        return recommendations[:top_k]
    
    def get_hybrid_recommendations(self, query: str = None, user_id: str = None, top_k: int = 10) -> List[Dict]:
        """Get hybrid recommendations combining multiple methods"""
        all_recommendations = []
        
        # Content-based recommendations
        if query:
            tfidf_recs = self.get_tfidf_recommendations(query, top_k//2)
            semantic_recs = self.get_semantic_recommendations(query, top_k//2)
            all_recommendations.extend(tfidf_recs)
            all_recommendations.extend(semantic_recs)
        
        # Collaborative filtering
        if user_id:
            collab_recs = self.get_collaborative_recommendations(user_id, top_k//2)
            all_recommendations.extend(collab_recs)
        
        # Popular recommendations as fallback
        if not all_recommendations:
            all_recommendations = self.get_popular_recommendations(top_k)
        
        # Remove duplicates and combine scores
        seen_ids = set()
        unique_recommendations = []
        
        for rec in all_recommendations:
            if rec['id'] not in seen_ids:
                seen_ids.add(rec['id'])
                unique_recommendations.append(rec)
        
        # Sort by similarity score
        unique_recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return unique_recommendations[:top_k]
    
    def add_user_interaction(self, user_id: str, content_id: int, interaction_type: str, rating: Optional[float] = None):
        """Add user interaction and potentially retrain models"""
        self.db.add_interaction(user_id, content_id, interaction_type, rating)
        
        # Optionally retrain collaborative filtering model
        # For production, you might want to do this periodically rather than on every interaction
    
    def get_content_details(self, content_id: int) -> Optional[Dict]:
        """Get detailed information about specific content"""
        return self.db.get_content_by_id(content_id)
