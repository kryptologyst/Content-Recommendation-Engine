// Content Recommendation Engine Frontend JavaScript

class RecommendationApp {
    constructor() {
        this.currentUser = 'user1';
        this.currentContentId = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.updateCurrentUser();
    }

    bindEvents() {
        // Search functionality
        document.getElementById('search-btn').addEventListener('click', () => this.getRecommendations());
        document.getElementById('clear-btn').addEventListener('click', () => this.clearSearch());
        document.getElementById('show-all-btn').addEventListener('click', () => this.showAllContent());
        
        // User history
        document.getElementById('load-history-btn').addEventListener('click', () => this.loadUserHistory());
        
        // Modal interactions
        document.getElementById('like-btn').addEventListener('click', () => this.likeContent());
        document.getElementById('view-btn').addEventListener('click', () => this.markAsViewed());
        
        // User ID change
        document.getElementById('user-id').addEventListener('change', (e) => {
            this.currentUser = e.target.value || 'guest';
            this.updateCurrentUser();
        });

        // Enter key for search
        document.getElementById('search-query').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.getRecommendations();
            }
        });
    }

    updateCurrentUser() {
        document.getElementById('current-user').textContent = this.currentUser;
    }

    async getRecommendations() {
        const query = document.getElementById('search-query').value.trim();
        const userId = document.getElementById('user-id').value.trim();
        const method = document.getElementById('recommendation-method').value;

        if (!query && method !== 'collaborative' && method !== 'popular') {
            this.showError('Please enter a search query or select collaborative/popular method');
            return;
        }

        this.showLoading(true);

        try {
            const response = await fetch('/api/recommendations', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query,
                    user_id: userId,
                    method: method,
                    top_k: 10
                })
            });

            const data = await response.json();

            if (data.success) {
                this.displayRecommendations(data.recommendations, data.method, data.query);
            } else {
                this.showError(data.error || 'Failed to get recommendations');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }

    async showAllContent() {
        this.showLoading(true);

        try {
            const response = await fetch('/api/content/all');
            const data = await response.json();

            if (data.success) {
                // Add method and similarity score for display consistency
                const contentWithMeta = data.content.map(item => ({
                    ...item,
                    method: 'all',
                    similarity_score: item.rating / 5 // Normalize rating as score
                }));
                this.displayRecommendations(contentWithMeta, 'all', 'All Content');
            } else {
                this.showError(data.error || 'Failed to load content');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }

    displayRecommendations(recommendations, method, query) {
        const container = document.getElementById('results-container');
        const infoElement = document.getElementById('results-info');

        if (!recommendations || recommendations.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-search"></i>
                    <h5>No recommendations found</h5>
                    <p>Try adjusting your search query or method</p>
                </div>
            `;
            infoElement.textContent = '';
            return;
        }

        infoElement.textContent = `Found ${recommendations.length} recommendations using ${method.toUpperCase()} method`;

        const html = recommendations.map((item, index) => `
            <div class="content-item new" onclick="app.showContentDetails(${item.id})" data-content-id="${item.id}">
                <div class="content-title">${this.escapeHtml(item.title)}</div>
                <div class="content-description">${this.escapeHtml(item.description)}</div>
                
                <div class="content-meta">
                    <span class="badge-category">
                        <i class="fas fa-folder me-1"></i>
                        ${this.escapeHtml(item.category)}
                    </span>
                    <span class="badge-score">
                        <i class="fas fa-star me-1"></i>
                        Score: ${item.similarity_score.toFixed(3)}
                    </span>
                    <span class="badge-method">
                        <i class="fas fa-cog me-1"></i>
                        ${item.method.toUpperCase()}
                    </span>
                    <div class="stats-item">
                        <i class="fas fa-eye"></i>
                        ${item.view_count} views
                    </div>
                    <div class="stats-item">
                        <i class="fas fa-star"></i>
                        ${item.rating.toFixed(1)}/5.0
                    </div>
                </div>

                ${item.tags ? `
                    <div class="content-tags">
                        ${item.tags.split(',').map(tag => 
                            `<span class="tag">${this.escapeHtml(tag.trim())}</span>`
                        ).join('')}
                    </div>
                ` : ''}
            </div>
        `).join('');

        container.innerHTML = html;

        // Add animation delay for staggered effect
        setTimeout(() => {
            document.querySelectorAll('.content-item.new').forEach((item, index) => {
                setTimeout(() => {
                    item.style.animationDelay = `${index * 0.1}s`;
                }, index * 50);
            });
        }, 100);
    }

    async showContentDetails(contentId) {
        this.currentContentId = contentId;

        try {
            const response = await fetch(`/api/content/${contentId}`);
            const data = await response.json();

            if (data.success) {
                const content = data.content;
                
                document.getElementById('contentModalTitle').textContent = content.title;
                document.getElementById('contentModalBody').innerHTML = `
                    <div class="content-detail-stats">
                        <div class="stat-card">
                            <div class="stat-value">${content.view_count}</div>
                            <div class="stat-label">Views</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${content.rating.toFixed(1)}</div>
                            <div class="stat-label">Rating</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${content.category}</div>
                            <div class="stat-label">Category</div>
                        </div>
                    </div>
                    
                    <h6>Description</h6>
                    <p>${this.escapeHtml(content.description)}</p>
                    
                    ${content.tags ? `
                        <h6>Tags</h6>
                        <div class="content-tags mb-3">
                            ${content.tags.split(',').map(tag => 
                                `<span class="tag">${this.escapeHtml(tag.trim())}</span>`
                            ).join('')}
                        </div>
                    ` : ''}
                    
                    ${content.url ? `
                        <h6>URL</h6>
                        <p><a href="${content.url}" target="_blank" class="btn btn-outline-primary btn-sm">
                            <i class="fas fa-external-link-alt me-1"></i>
                            Visit Content
                        </a></p>
                    ` : ''}
                `;

                const modal = new bootstrap.Modal(document.getElementById('contentModal'));
                modal.show();
            } else {
                this.showError(data.error || 'Failed to load content details');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        }
    }

    async likeContent() {
        if (!this.currentContentId) return;

        try {
            const response = await fetch('/api/interaction', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    user_id: this.currentUser,
                    content_id: this.currentContentId,
                    interaction_type: 'like',
                    rating: 4.5
                })
            });

            const data = await response.json();

            if (data.success) {
                this.showSuccess('Content liked successfully!');
                bootstrap.Modal.getInstance(document.getElementById('contentModal')).hide();
            } else {
                this.showError(data.error || 'Failed to like content');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        }
    }

    async markAsViewed() {
        if (!this.currentContentId) return;

        try {
            const response = await fetch('/api/interaction', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    user_id: this.currentUser,
                    content_id: this.currentContentId,
                    interaction_type: 'view'
                })
            });

            const data = await response.json();

            if (data.success) {
                this.showSuccess('Content marked as viewed!');
                bootstrap.Modal.getInstance(document.getElementById('contentModal')).hide();
            } else {
                this.showError(data.error || 'Failed to mark as viewed');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        }
    }

    async loadUserHistory() {
        const userId = this.currentUser;

        try {
            const response = await fetch(`/api/user/${userId}/history`);
            const data = await response.json();

            if (data.success) {
                this.displayUserHistory(data.interactions);
            } else {
                this.showError(data.error || 'Failed to load user history');
            }
        } catch (error) {
            this.showError('Network error: ' + error.message);
        }
    }

    displayUserHistory(interactions) {
        const container = document.getElementById('history-container');

        if (!interactions || interactions.length === 0) {
            container.innerHTML = '<div class="text-muted">No interaction history found for this user.</div>';
            return;
        }

        const html = interactions.map(interaction => `
            <div class="history-item ${interaction.interaction_type}">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <h6 class="mb-1">${this.escapeHtml(interaction.title)}</h6>
                        <small class="text-muted">
                            <i class="fas fa-${interaction.interaction_type === 'like' ? 'heart' : 'eye'} me-1"></i>
                            ${interaction.interaction_type.toUpperCase()}
                            ${interaction.rating ? ` (Rating: ${interaction.rating})` : ''}
                        </small>
                    </div>
                    <small class="text-muted">${new Date(interaction.timestamp).toLocaleDateString()}</small>
                </div>
                <div class="mt-2">
                    <span class="badge bg-secondary me-1">${interaction.category}</span>
                    ${interaction.tags ? interaction.tags.split(',').map(tag => 
                        `<span class="badge bg-light text-dark me-1">${tag.trim()}</span>`
                    ).join('') : ''}
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    clearSearch() {
        document.getElementById('search-query').value = '';
        document.getElementById('results-container').innerHTML = `
            <div class="text-center text-muted py-5">
                <i class="fas fa-search fa-3x mb-3"></i>
                <p>Enter a search query or select a recommendation method to get started!</p>
            </div>
        `;
        document.getElementById('results-info').textContent = '';
    }

    showLoading(show) {
        const loading = document.getElementById('loading');
        const container = document.getElementById('results-container');
        
        if (show) {
            loading.style.display = 'block';
            container.style.display = 'none';
        } else {
            loading.style.display = 'none';
            container.style.display = 'block';
        }
    }

    showError(message) {
        this.showAlert(message, 'danger');
    }

    showSuccess(message) {
        this.showAlert(message, 'success');
    }

    showAlert(message, type) {
        // Remove existing alerts
        const existingAlerts = document.querySelectorAll('.alert-custom');
        existingAlerts.forEach(alert => alert.remove());

        // Create new alert
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show alert-custom`;
        alert.style.position = 'fixed';
        alert.style.top = '20px';
        alert.style.right = '20px';
        alert.style.zIndex = '9999';
        alert.style.minWidth = '300px';
        
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(alert);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alert.parentNode) {
                alert.remove();
            }
        }, 5000);
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new RecommendationApp();
});
