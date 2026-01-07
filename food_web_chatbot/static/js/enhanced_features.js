// enhanced_features.js - Simplified version without email dependencies
console.log('🚀 Enhanced features loaded!');

// Search functionality
class AdvancedSearch {
    constructor() {
        this.currentQuery = '';
        this.currentCategory = 'all';
        this.init();
    }

    init() {
        this.setupSearch();
        this.setupFilters();
        this.loadPopularItems();
    }

    setupSearch() {
        const searchInput = document.getElementById('searchInput');
        const searchButton = document.getElementById('searchButton');

        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                this.currentQuery = e.target.value;
                this.debouncedSearch();
            });

            searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.performSearch();
                }
            });
        }

        if (searchButton) {
            searchButton.addEventListener('click', () => {
                this.performSearch();
            });
        }
    }

    setupFilters() {
        const categoryFilter = document.getElementById('categoryFilter');

        if (categoryFilter) {
            categoryFilter.addEventListener('change', (e) => {
                this.currentCategory = e.target.value;
                this.performSearch();
            });
        }
    }

    async performSearch() {
        try {
            const params = new URLSearchParams({
                q: this.currentQuery,
                category: this.currentCategory
            });

            const response = await fetch(`/api/search?${params}`);
            const data = await response.json();

            if (data.success) {
                this.displaySearchResults(data.results);
            } else {
                console.error('Search error:', data.error);
            }
        } catch (error) {
            console.error('Search failed:', error);
        }
    }

    displaySearchResults(results) {
        const menuGrid = document.getElementById('menuGrid');
        if (!menuGrid) return;

        if (results.length === 0) {
            menuGrid.innerHTML = `
                <div style="grid-column: 1 / -1; text-align: center; padding: 3rem;">
                    <div style="font-size: 4rem; color: var(--light-gray); margin-bottom: 1rem;">
                        <i class="fas fa-search"></i>
                    </div>
                    <h3 style="color: var(--dark);">No items found</h3>
                    <p style="color: var(--gray);">Try adjusting your search criteria</p>
                </div>
            `;
            return;
        }

        menuGrid.innerHTML = results.map(item => `
            <div class="menu-card" data-category="${item.category}">
                <div class="menu-card-image">
                    <img src="${item.image_url}" alt="${item.name}" onerror="this.src='https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=400'">
                    <div class="menu-card-badge">${item.category}</div>
                    ${item.avg_rating > 0 ? `
                        <div class="rating-badge">
                            <i class="fas fa-star"></i> ${item.avg_rating}
                        </div>
                    ` : ''}
                    <div class="favorite-icon" onclick="toggleFavorite('${item.name}')">
                        <i class="fas fa-heart"></i>
                    </div>
                </div>
                <div class="menu-card-content">
                    <h3 class="menu-card-title">${item.name.replace(/-/g, ' ').title()}</h3>
                    <p class="menu-card-description">${item.description}</p>
                    ${item.avg_rating > 0 ? `
                        <div class="menu-card-rating">
                            <div class="stars">
                                ${this.generateStars(item.avg_rating)}
                            </div>
                            <span class="review-count">(${item.review_count})</span>
                        </div>
                    ` : ''}
                    <div class="menu-card-footer">
                        <span class="menu-card-price">$${item.price.toFixed(2)}</span>
                        <button class="btn-add-cart" onclick="quickAddToCart('${item.name}')">
                            <i class="fas fa-plus"></i>
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }

    generateStars(rating) {
        const fullStars = Math.floor(rating);
        const hasHalfStar = rating % 1 >= 0.5;
        let stars = '';

        for (let i = 0; i < fullStars; i++) {
            stars += '<i class="fas fa-star"></i>';
        }

        if (hasHalfStar) {
            stars += '<i class="fas fa-star-half-alt"></i>';
        }

        const emptyStars = 5 - fullStars - (hasHalfStar ? 1 : 0);
        for (let i = 0; i < emptyStars; i++) {
            stars += '<i class="far fa-star"></i>';
        }

        return stars;
    }

    async loadPopularItems() {
        try {
            const response = await fetch('/api/popular-items');
            const data = await response.json();

            if (data.success) {
                this.displayPopularItems(data.popular_items);
            }
        } catch (error) {
            console.error('Failed to load popular items:', error);
        }
    }

    displayPopularItems(items) {
        const popularSection = document.getElementById('popularItemsSection');
        if (!popularSection || items.length === 0) return;

        popularSection.innerHTML = items.map(item => `
            <div class="popular-item-card">
                <div class="popular-badge">
                    <i class="fas fa-fire"></i> Popular
                </div>
                <img src="${item.image_url}" alt="${item.name}">
                <div class="popular-item-content">
                    <h4>${item.name.replace(/-/g, ' ').title()}</h4>
                    <div class="popular-stats">
                        <span class="orders">
                            <i class="fas fa-shopping-bag"></i> ${item.order_count} orders
                        </span>
                        ${item.avg_rating > 0 ? `
                            <span class="rating">
                                <i class="fas fa-star"></i> ${item.avg_rating}
                            </span>
                        ` : ''}
                    </div>
                    <div class="popular-item-footer">
                        <span class="price">$${item.price.toFixed(2)}</span>
                        <button class="btn-add-cart" onclick="quickAddToCart('${item.name}')">
                            <i class="fas fa-plus"></i>
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }

    debouncedSearch() {
        clearTimeout(this.debounceTimer);
        this.debounceTimer = setTimeout(() => {
            this.performSearch();
        }, 300);
    }
}

// Initialize enhanced features when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize advanced search if search elements exist
    if (document.getElementById('searchInput') || document.getElementById('menuGrid')) {
        window.advancedSearch = new AdvancedSearch();
    }

    console.log('✅ Enhanced features initialized!');
});