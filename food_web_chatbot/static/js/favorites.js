// favorites.js - Dedicated favorite functionality
console.log('❤️ Favorites.js loaded');

// Global favorite functions
window.toggleFavorite = async function(itemName) {
    console.log('❤️ Toggling favorite for:', itemName);
    
    if (!itemName) {
        console.error('❌ No item name provided');
        return;
    }
    
    // Show loading state
    const heartIcon = findHeartIcon(itemName);
    if (heartIcon) {
        heartIcon.classList.add('loading');
    }
    
    try {
        console.log('📡 Sending favorite request for:', itemName);
        
        const response = await fetch(`/api/favorite/${encodeURIComponent(itemName)}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            credentials: 'same-origin'
        });
        
        console.log('📡 Response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('✅ Favorite API response:', data);
        
        if (data.success) {
            handleFavoriteSuccess(data, itemName);
        } else {
            throw new Error(data.message || 'Failed to update favorites');
        }
        
    } catch (error) {
        console.error('❌ Favorite toggle error:', error);
        showToast('Failed to update favorites. Please try again.', 'error');
    } finally {
        // Remove loading state
        if (heartIcon) {
            heartIcon.classList.remove('loading');
        }
    }
};

// Find heart icon for specific item
function findHeartIcon(itemName) {
    const heartIcons = document.querySelectorAll('.favorite-icon');
    for (let icon of heartIcons) {
        const card = icon.closest('.menu-card');
        if (card) {
            const cardItemName = card.querySelector('.menu-card-title')?.textContent.toLowerCase().replace(/ /g, '-');
            if (cardItemName === itemName) {
                return icon;
            }
        }
    }
    return null;
}

// Handle successful favorite toggle
function handleFavoriteSuccess(data, itemName) {
    if (data.success) {
        showToast(data.message);
        
        // Update heart icon
        const heartIcon = findHeartIcon(itemName);
        if (heartIcon) {
            if (data.action === 'added') {
                heartIcon.classList.add('active');
                console.log('✅ Heart icon activated for:', itemName);
            } else {
                heartIcon.classList.remove('active');
                console.log('❌ Heart icon deactivated for:', itemName);
            }
        }
        
        // Reload favorites page if needed
        if (window.location.pathname === '/favorites' && data.action === 'removed') {
            setTimeout(() => location.reload(), 1000);
        }
    } else {
        showToast(data.message || 'Failed to update favorites', 'error');
    }
}

// Show login prompt for guests
window.showLoginPrompt = function() {
    if (confirm('Please login to add items to favorites! Would you like to login now?')) {
        window.location.href = '/login?next=' + encodeURIComponent(window.location.pathname);
    }
};

// Show toast notification
function showToast(message, type = 'success') {
    // Use existing toast from main script or create one
    const existingToast = document.getElementById('toast');
    const existingToastMessage = document.getElementById('toastMessage');
    
    if (existingToast && existingToastMessage) {
        existingToastMessage.textContent = message;
        existingToast.className = `toast ${type}`;
        existingToast.classList.add('show');
        
        setTimeout(() => {
            existingToast.classList.remove('show');
        }, 3000);
    } else {
        // Create temporary toast
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.style.cssText = `
            position: fixed;
            top: 100px;
            right: 20px;
            background: ${type === 'success' ? '#51CF66' : '#FF6B6B'};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 12px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
            z-index: 10000;
            transform: translateX(400px);
            transition: all 0.3s ease;
        `;
        toast.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check' : 'exclamation'}-circle"></i>
            <span>${message}</span>
        `;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.style.transform = 'translateX(0)';
        }, 10);
        
        setTimeout(() => {
            toast.style.transform = 'translateX(400px)';
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 3000);
    }
}

console.log('✅ Favorites.js ready');