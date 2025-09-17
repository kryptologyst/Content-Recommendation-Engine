import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from recommendation_engine import ContentRecommendationEngine
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Content Recommendation Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize the recommendation engine
@st.cache_resource
def load_recommendation_engine():
    return ContentRecommendationEngine()

rec_engine = load_recommendation_engine()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .content-card {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .method-badge {
        background: #007bff;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
        margin-right: 0.5rem;
    }
    .score-badge {
        background: #28a745;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">🧠 Content Recommendation Engine</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("🎯 Recommendation Settings")

# User settings
user_id = st.sidebar.text_input("User ID", value="user1", help="Enter your user ID for personalized recommendations")

# Method selection
method = st.sidebar.selectbox(
    "Recommendation Method",
    ["hybrid", "semantic", "tfidf", "collaborative", "popular"],
    help="Choose the recommendation algorithm"
)

# Number of recommendations
top_k = st.sidebar.slider("Number of Recommendations", 1, 20, 10)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🔍 Search & Recommendations")
    
    # Search input
    query = st.text_input(
        "Search Query",
        placeholder="Enter keywords, topics, or technologies...",
        help="Enter your search query to get personalized recommendations"
    )
    
    # Search button
    search_clicked = st.button("🚀 Get Recommendations", type="primary")
    
    # Show all content button
    show_all = st.button("📋 Show All Content")

with col2:
    st.header("📊 Quick Stats")
    
    # Display some quick stats
    if rec_engine.content_data:
        total_content = len(rec_engine.content_data)
        avg_rating = np.mean([item['rating'] for item in rec_engine.content_data])
        total_views = sum([item['view_count'] for item in rec_engine.content_data])
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>{total_content}</h3>
            <p>Total Content Items</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>{avg_rating:.1f}/5.0</h3>
            <p>Average Rating</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>{total_views:,}</h3>
            <p>Total Views</p>
        </div>
        """, unsafe_allow_html=True)

# Results section
st.header("✨ Recommendations")

if search_clicked or show_all:
    with st.spinner("Finding the best content for you..."):
        try:
            if show_all:
                # Show all content
                recommendations = []
                for content in rec_engine.content_data:
                    content_copy = content.copy()
                    content_copy['similarity_score'] = content['rating'] / 5
                    content_copy['method'] = 'all'
                    recommendations.append(content_copy)
                recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
                recommendations = recommendations[:top_k]
                st.success(f"Showing all content (top {len(recommendations)} items)")
            else:
                # Get recommendations based on method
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
                
                if recommendations:
                    st.success(f"Found {len(recommendations)} recommendations using {method.upper()} method")
                else:
                    st.warning("No recommendations found. Try adjusting your search query or method.")
            
            # Display recommendations
            if recommendations:
                for i, item in enumerate(recommendations):
                    with st.container():
                        st.markdown(f"""
                        <div class="content-card">
                            <h4>{item['title']}</h4>
                            <p>{item['description']}</p>
                            <div style="margin: 1rem 0;">
                                <span class="method-badge">{item['method'].upper()}</span>
                                <span class="score-badge">Score: {item['similarity_score']:.3f}</span>
                            </div>
                            <div style="display: flex; gap: 1rem; font-size: 0.9rem; color: #666;">
                                <span>📁 {item['category']}</span>
                                <span>👁️ {item['view_count']} views</span>
                                <span>⭐ {item['rating']:.1f}/5.0</span>
                            </div>
                            {f"<div style='margin-top: 0.5rem;'><strong>Tags:</strong> {item['tags']}</div>" if item.get('tags') else ""}
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Interaction buttons
                        col_like, col_view, col_details = st.columns([1, 1, 2])
                        
                        with col_like:
                            if st.button(f"👍 Like", key=f"like_{item['id']}"):
                                rec_engine.add_user_interaction(user_id, item['id'], 'like', 4.5)
                                st.success("Liked!")
                        
                        with col_view:
                            if st.button(f"👁️ View", key=f"view_{item['id']}"):
                                rec_engine.add_user_interaction(user_id, item['id'], 'view')
                                st.success("Marked as viewed!")
                        
                        with col_details:
                            if item.get('url'):
                                st.markdown(f"[🔗 Visit Content]({item['url']})")
                        
                        st.divider()
        
        except Exception as e:
            st.error(f"Error getting recommendations: {str(e)}")

# Analytics section
st.header("📈 Analytics & Insights")

if rec_engine.content_data:
    col1, col2 = st.columns(2)
    
    with col1:
        # Category distribution
        categories = [item['category'] for item in rec_engine.content_data]
        category_counts = pd.Series(categories).value_counts()
        
        fig_cat = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title="Content Distribution by Category"
        )
        st.plotly_chart(fig_cat, use_container_width=True)
    
    with col2:
        # Rating vs Views scatter plot
        ratings = [item['rating'] for item in rec_engine.content_data]
        views = [item['view_count'] for item in rec_engine.content_data]
        titles = [item['title'][:30] + "..." if len(item['title']) > 30 else item['title'] for item in rec_engine.content_data]
        
        fig_scatter = px.scatter(
            x=views,
            y=ratings,
            hover_name=titles,
            title="Content Rating vs View Count",
            labels={'x': 'View Count', 'y': 'Rating'}
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

# User History section
st.header("📚 User Activity History")

if st.button("🔄 Load User History"):
    try:
        interactions = rec_engine.db.get_user_interactions(user_id)
        
        if interactions:
            st.success(f"Found {len(interactions)} interactions for user {user_id}")
            
            # Create a DataFrame for better display
            df_interactions = pd.DataFrame(interactions)
            df_interactions['timestamp'] = pd.to_datetime(df_interactions['timestamp'])
            
            # Display interactions
            for interaction in interactions:
                interaction_type_icon = "👍" if interaction['interaction_type'] == 'like' else "👁️"
                st.markdown(f"""
                <div class="content-card">
                    <div style="display: flex; justify-content: between; align-items: center;">
                        <div>
                            <h5>{interaction_type_icon} {interaction['title']}</h5>
                            <p><strong>Action:</strong> {interaction['interaction_type'].upper()}</p>
                            <p><strong>Category:</strong> {interaction['category']}</p>
                            {f"<p><strong>Rating:</strong> {interaction['rating']}</p>" if interaction['rating'] else ""}
                        </div>
                        <div style="text-align: right; color: #666;">
                            {interaction['timestamp'][:10]}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info(f"No interaction history found for user {user_id}")
    
    except Exception as e:
        st.error(f"Error loading user history: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p>🧠 Content Recommendation Engine | Built with Streamlit, scikit-learn, and Sentence Transformers</p>
    <p>Features: TF-IDF, Semantic Search, Collaborative Filtering, and Hybrid Recommendations</p>
</div>
""", unsafe_allow_html=True)
