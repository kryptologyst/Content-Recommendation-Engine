import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class ContentDatabase:
    def __init__(self, db_path: str = "content_recommendations.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Content table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT,
                tags TEXT,
                url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                view_count INTEGER DEFAULT 0,
                rating REAL DEFAULT 0.0
            )
        ''')
        
        # User interactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                content_id INTEGER,
                interaction_type TEXT,
                rating REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (content_id) REFERENCES content (id)
            )
        ''')
        
        # User preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE,
                preferred_categories TEXT,
                preferred_tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Populate with sample data if empty
        self.populate_sample_data()
    
    def populate_sample_data(self):
        """Add sample content if database is empty"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM content")
        if cursor.fetchone()[0] == 0:
            sample_content = [
                ("Python Programming Fundamentals", "Learn Python programming with hands-on projects and challenges.", "Programming", "python,programming,beginner", "https://example.com/python-basics", 150, 4.5),
                ("Machine Learning Model Tuning", "10 tips for effective machine learning model tuning and evaluation.", "Machine Learning", "ml,tuning,optimization", "https://example.com/ml-tuning", 89, 4.2),
                ("React Components Guide", "Understanding React components, props, and state management.", "Web Development", "react,javascript,frontend", "https://example.com/react-guide", 203, 4.7),
                ("Flask REST API Tutorial", "How to build REST APIs using Flask and deploy them with Docker.", "Backend Development", "flask,api,docker", "https://example.com/flask-api", 134, 4.3),
                ("Deep Learning with PyTorch", "Exploring deep learning with PyTorch: CNNs and RNNs explained.", "Deep Learning", "pytorch,cnn,rnn,neural-networks", "https://example.com/pytorch-dl", 267, 4.8),
                ("Django Web Development", "Getting started with Django: Build your first web application.", "Web Development", "django,python,web", "https://example.com/django-start", 178, 4.4),
                ("Natural Language Processing", "Natural Language Processing basics with spaCy and NLTK.", "NLP", "nlp,spacy,nltk,text-processing", "https://example.com/nlp-basics", 156, 4.6),
                ("SQL for Data Analysis", "Master SQL for data analysis and reporting in modern systems.", "Data Analysis", "sql,data,analysis,database", "https://example.com/sql-analysis", 198, 4.5),
                ("Data Visualization Python", "Data visualization using Matplotlib and Seaborn in Python.", "Data Science", "matplotlib,seaborn,visualization", "https://example.com/data-viz", 145, 4.3),
                ("ML Model Deployment", "Deploying machine learning models using FastAPI and Streamlit.", "MLOps", "fastapi,streamlit,deployment,ml", "https://example.com/ml-deploy", 112, 4.4),
                ("Advanced JavaScript Concepts", "Master closures, promises, and async/await in JavaScript.", "Programming", "javascript,advanced,async", "https://example.com/js-advanced", 189, 4.6),
                ("Docker Containerization", "Complete guide to Docker containers and orchestration.", "DevOps", "docker,containers,devops", "https://example.com/docker-guide", 167, 4.5),
                ("AWS Cloud Architecture", "Building scalable applications on AWS cloud platform.", "Cloud Computing", "aws,cloud,architecture", "https://example.com/aws-arch", 234, 4.7),
                ("Kubernetes Fundamentals", "Container orchestration with Kubernetes from basics to advanced.", "DevOps", "kubernetes,orchestration,containers", "https://example.com/k8s-basics", 156, 4.4),
                ("TensorFlow Deep Learning", "Building neural networks with TensorFlow and Keras.", "Deep Learning", "tensorflow,keras,neural-networks", "https://example.com/tf-dl", 198, 4.6)
            ]
            
            cursor.executemany('''
                INSERT INTO content (title, description, category, tags, url, view_count, rating)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', sample_content)
            
            # Add sample user interactions
            sample_interactions = [
                ("user1", 1, "view", None),
                ("user1", 2, "like", 4.5),
                ("user1", 5, "view", None),
                ("user2", 3, "like", 4.0),
                ("user2", 6, "view", None),
                ("user2", 7, "like", 4.8),
            ]
            
            cursor.executemany('''
                INSERT INTO user_interactions (user_id, content_id, interaction_type, rating)
                VALUES (?, ?, ?, ?)
            ''', sample_interactions)
            
            conn.commit()
        
        conn.close()
    
    def get_all_content(self) -> List[Dict]:
        """Retrieve all content from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, description, category, tags, url, view_count, rating
            FROM content
        ''')
        
        columns = ['id', 'title', 'description', 'category', 'tags', 'url', 'view_count', 'rating']
        content = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return content
    
    def get_user_interactions(self, user_id: str) -> List[Dict]:
        """Get user interaction history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ui.*, c.title, c.category, c.tags
            FROM user_interactions ui
            JOIN content c ON ui.content_id = c.id
            WHERE ui.user_id = ?
            ORDER BY ui.timestamp DESC
        ''', (user_id,))
        
        columns = ['id', 'user_id', 'content_id', 'interaction_type', 'rating', 'timestamp', 'title', 'category', 'tags']
        interactions = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return interactions
    
    def add_interaction(self, user_id: str, content_id: int, interaction_type: str, rating: Optional[float] = None):
        """Add user interaction"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_interactions (user_id, content_id, interaction_type, rating)
            VALUES (?, ?, ?, ?)
        ''', (user_id, content_id, interaction_type, rating))
        
        # Update view count if it's a view interaction
        if interaction_type == "view":
            cursor.execute('''
                UPDATE content SET view_count = view_count + 1 WHERE id = ?
            ''', (content_id,))
        
        conn.commit()
        conn.close()
    
    def get_content_by_id(self, content_id: int) -> Optional[Dict]:
        """Get specific content by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, description, category, tags, url, view_count, rating
            FROM content WHERE id = ?
        ''', (content_id,))
        
        row = cursor.fetchone()
        if row:
            columns = ['id', 'title', 'description', 'category', 'tags', 'url', 'view_count', 'rating']
            content = dict(zip(columns, row))
        else:
            content = None
        
        conn.close()
        return content
