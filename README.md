# Content Recommendation Engine

A modern, full-featured content recommendation system that uses multiple machine learning techniques to provide personalized content suggestions. This project demonstrates various recommendation approaches including TF-IDF, semantic search with transformers, collaborative filtering, and hybrid methods.

## Features

### Multiple Recommendation Methods
- **TF-IDF + Cosine Similarity**: Traditional text-based similarity matching
- **Semantic Search**: Advanced similarity using Sentence Transformers (all-MiniLM-L6-v2)
- **Collaborative Filtering**: User behavior-based recommendations
- **Popular Content**: Trending content based on views and ratings
- **Hybrid Approach**: Combines multiple methods for optimal results

### Advanced Capabilities
- **FAISS Integration**: Fast similarity search for large-scale content
- **SQLite Database**: Persistent storage for content and user interactions
- **User Interaction Tracking**: Likes, views, and rating system
- **Real-time Model Updates**: Dynamic recommendation improvement
- **Multiple UI Options**: Flask web app and Streamlit dashboard

### Modern Tech Stack
- **Backend**: Python 3.8+, Flask, SQLite
- **ML/AI**: scikit-learn, Sentence Transformers, FAISS, NumPy, Pandas
- **Frontend**: Bootstrap 5, JavaScript ES6+, Plotly (for Streamlit)
- **UI Frameworks**: Flask + Bootstrap, Streamlit

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone the repository**
```bash
git clone <repository-url>
cd 0070_Content_recommendation_engine
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Initialize the database**
```bash
python -c "from database import ContentDatabase; ContentDatabase()"
```

## Usage

### Option 1: Flask Web Application

Start the Flask server:
```bash
python app.py
```

Visit `http://localhost:5000` in your browser to access the web interface.

### Option 2: Streamlit Dashboard

Launch the Streamlit app:
```bash
streamlit run streamlit_app.py
```

The dashboard will open automatically in your browser.

### Option 3: Python API

```python
from recommendation_engine import ContentRecommendationEngine

# Initialize the engine
rec_engine = ContentRecommendationEngine()

# Get semantic recommendations
recommendations = rec_engine.get_semantic_recommendations("machine learning", top_k=5)

# Get hybrid recommendations
hybrid_recs = rec_engine.get_hybrid_recommendations(
    query="python programming", 
    user_id="user1", 
    top_k=10
)

# Add user interaction
rec_engine.add_user_interaction("user1", 1, "like", 4.5)
```

## Web Interface Features

### 🔍 Search & Discovery
- **Smart Search**: Enter keywords to find relevant content
- **Method Selection**: Choose from 5 different recommendation algorithms
- **User Personalization**: Enter user ID for personalized recommendations
- **Real-time Results**: Instant recommendations with similarity scores

### 📊 Content Interaction
- **Detailed View**: Click any content item to see full details
- **User Actions**: Like content or mark as viewed
- **Rating System**: Rate content to improve future recommendations
- **Activity Tracking**: View user interaction history

### 📈 Analytics Dashboard (Streamlit)
- **Content Distribution**: Visual breakdown by categories
- **Performance Metrics**: Rating vs. view count analysis
- **User Insights**: Interaction patterns and preferences
- **Real-time Stats**: Live content and user statistics

## Architecture

### Core Components

1. **ContentDatabase** (`database.py`)
   - SQLite database management
   - Content and user interaction storage
   - Sample data population

2. **ContentRecommendationEngine** (`recommendation_engine.py`)
   - Multiple recommendation algorithms
   - Model training and caching
   - FAISS index management

3. **Flask API** (`app.py`)
   - RESTful API endpoints
   - User interaction handling
   - Content management

4. **Web Interface** (`templates/`, `static/`)
   - Modern Bootstrap 5 UI
   - Interactive JavaScript frontend
   - Responsive design

5. **Streamlit Dashboard** (`streamlit_app.py`)
   - Analytics and visualization
   - Alternative user interface
   - Real-time metrics

### Database Schema

```sql
-- Content table
CREATE TABLE content (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT,
    tags TEXT,
    url TEXT,
    view_count INTEGER DEFAULT 0,
    rating REAL DEFAULT 0.0
);

-- User interactions
CREATE TABLE user_interactions (
    id INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    content_id INTEGER,
    interaction_type TEXT,
    rating REAL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔧 API Endpoints

### Content Recommendations
- `POST /api/recommendations` - Get personalized recommendations
- `GET /api/content/all` - Retrieve all content
- `GET /api/content/<id>` - Get specific content details

### User Interactions
- `POST /api/interaction` - Record user interaction
- `GET /api/user/<user_id>/history` - Get user activity history

### Example API Usage

```javascript
// Get recommendations
fetch('/api/recommendations', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        query: "machine learning",
        user_id: "user1",
        method: "hybrid",
        top_k: 10
    })
})

// Record interaction
fetch('/api/interaction', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        user_id: "user1",
        content_id: 5,
        interaction_type: "like",
        rating: 4.5
    })
})
```

## Sample Data

The system comes with 15 pre-loaded content items covering:
- **Programming**: Python, JavaScript, SQL
- **Machine Learning**: PyTorch, TensorFlow, Model Deployment
- **Web Development**: React, Django, Flask
- **DevOps**: Docker, Kubernetes, AWS
- **Data Science**: Visualization, NLP, Data Analysis

## Recommendation Algorithms

### 1. TF-IDF + Cosine Similarity
- Converts text to numerical vectors using term frequency
- Calculates similarity between content items
- Fast and interpretable results

### 2. Semantic Search (Sentence Transformers)
- Uses pre-trained transformer models
- Understands semantic meaning beyond keywords
- Better handling of synonyms and context

### 3. Collaborative Filtering
- Analyzes user behavior patterns
- Recommends based on similar users' preferences
- Improves with more user interactions

### 4. Popularity-Based
- Recommends trending content
- Based on view counts and ratings
- Good fallback for new users

### 5. Hybrid Approach
- Combines multiple methods
- Weighted scoring system
- Provides most accurate recommendations

## UI Screenshots

### Web Interface
- Clean, modern Bootstrap 5 design
- Responsive layout for all devices
- Interactive content cards with hover effects
- Real-time search and filtering

### Streamlit Dashboard
- Professional analytics interface
- Interactive charts and visualizations
- Real-time metrics and insights
- User-friendly controls

## Performance Optimizations

- **FAISS Integration**: Fast similarity search for large datasets
- **Model Caching**: Persistent storage of trained models
- **Lazy Loading**: Models loaded only when needed
- **Efficient Database Queries**: Optimized SQL with proper indexing
- **Frontend Optimization**: Minified assets and efficient JavaScript

## Future Enhancements

- **Deep Learning Models**: Neural collaborative filtering
- **Real-time Updates**: WebSocket integration for live recommendations
- **A/B Testing**: Framework for testing different algorithms
- **Content Embeddings**: Pre-computed embeddings for faster search
- **Multi-modal Content**: Support for images and videos
- **Advanced Analytics**: User journey tracking and conversion metrics

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **Sentence Transformers**: For semantic search capabilities
- **FAISS**: For efficient similarity search
- **Bootstrap**: For beautiful UI components
- **Streamlit**: For rapid dashboard development
- **Flask**: For lightweight web framework

## Support

For questions, issues, or contributions, please:
1. Check the [Issues](../../issues) page
2. Create a new issue with detailed description
3. Include steps to reproduce any bugs
4. Provide system information and error logs


# Content-Recommendation-Engine
