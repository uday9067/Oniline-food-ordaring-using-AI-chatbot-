// script.js - With enhanced chatbot debugging
console.log('🚀 script.js loaded successfully!');

// Global variables
let currentSearchTerm = '';
let currentFilter = 'all';

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('🎯 DOM fully loaded');
    updateCartCount();
    initCategoryFilter();
    initChatbot();
    console.log('✅ All systems initialized');
});

// Initialize category filter
function initCategoryFilter() {
    const categoryBtns = document.querySelectorAll('.category-btn');
    console.log('🏷️ Found category buttons:', categoryBtns.length);
    
    categoryBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const category = this.dataset.category;
            console.log('🎯 Category selected:', category);
            
            categoryBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            currentFilter = category;
            filterMenuItems();
        });
    });
}

function filterMenuItems() {
    const menuCards = document.querySelectorAll('.menu-card');
    let visibleCount = 0;

    menuCards.forEach(card => {
        const category = card.dataset.category;
        
        const matchesCategory = currentFilter === 'all' || category === currentFilter;
        
        if (matchesCategory) {
            card.style.display = 'block';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });
    console.log(`📊 Showing ${visibleCount} items`);
}

// Initialize chatbot
function initChatbot() {
    console.log('🤖 Initializing chatbot listeners');
    
    window.openChatbot = openChatbot;
    window.toggleChatbot = toggleChatbot;
    window.closeChatbot = closeChatbot;
    window.handleChatKeyPress = handleChatKeyPress;
    window.sendMessage = sendMessage;
    window.quickAddToCart = quickAddToCart;
    
    console.log('✅ All chatbot functions are now available');
}

// Chatbot Functions
function toggleChatbot() {
    console.log('🎯 toggleChatbot executed');
    const widget = document.getElementById('chatbotWidget');
    const toggle = document.getElementById('chatbotToggle');
    
    if (!widget) {
        console.error('❌ Chatbot widget not found - check HTML structure');
        return;
    }
    
    widget.classList.toggle('active');
    
    if (widget.classList.contains('active')) {
        console.log('📱 Opening chatbot');
        if (toggle) toggle.style.display = 'none';
        const input = document.getElementById('chatInput');
        if (input) {
            input.focus();
            console.log('✅ Chatbot input focused');
        } else {
            console.error('❌ Chatbot input not found');
        }
    } else {
        console.log('📱 Closing chatbot');
        if (toggle) toggle.style.display = 'flex';
    }
}

function openChatbot() {
    console.log('🎯 openChatbot executed');
    const widget = document.getElementById('chatbotWidget');
    const toggle = document.getElementById('chatbotToggle');
    
    if (!widget) {
        console.error('❌ Chatbot widget not found');
        return;
    }
    
    widget.classList.add('active');
    if (toggle) toggle.style.display = 'none';
    const input = document.getElementById('chatInput');
    if (input) {
        input.focus();
        console.log('✅ Chatbot opened and input focused');
    }
}

function closeChatbot() {
    console.log('🎯 closeChatbot executed');
    const widget = document.getElementById('chatbotWidget');
    const toggle = document.getElementById('chatbotToggle');
    
    if (widget) widget.classList.remove('active');
    if (toggle) toggle.style.display = 'flex';
}

function handleChatKeyPress(event) {
    console.log('⌨️ Key pressed:', event.key);
    if (event.key === 'Enter') {
        console.log('✅ Enter key detected, sending message');
        sendMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    if (!input) {
        console.error('❌ Chat input element not found');
        return;
    }
    
    const message = input.value.trim();
    console.log('💬 Attempting to send message:', message);
    
    if (!message) {
        console.log('💬 Empty message, ignoring');
        return;
    }
    
    // Add user message to chat
    addMessage(message, 'user');
    input.value = '';
    
    // Show typing indicator
    const typingId = addTypingIndicator();
    
    try {
        console.log('📡 Sending request to /api/chat');
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });
        
        console.log('📡 API response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('📡 API response data:', data);
        
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        if (data.response) {
            addMessage(data.response, 'bot');
            console.log('✅ Bot response added to chat');
        } else {
            addMessage("I didn't get a response. Please try again.", 'bot');
            console.error('❌ No response in API data');
        }
        
        // Update cart counts
        updateCartCount();
        
    } catch (error) {
        console.error('❌ Chat error:', error);
        removeTypingIndicator(typingId);
        addMessage('Sorry, I encountered an error. Please try again.', 'bot');
    }
}

function addMessage(text, sender) {
    const messagesContainer = document.getElementById('chatMessages');
    if (!messagesContainer) {
        console.error('❌ Chat messages container not found');
        return;
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = sender === 'bot' ? '<i class="fas fa-robot"></i>' : '<i class="fas fa-user"></i>';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    // Convert line breaks to HTML and handle markdown-style formatting
    let formattedText = text
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');
    
    content.innerHTML = `<p>${formattedText}</p>`;
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    console.log(`💬 Added ${sender} message:`, text.substring(0, 50) + '...');
}

function addTypingIndicator() {
    const messagesContainer = document.getElementById('chatMessages');
    if (!messagesContainer) {
        console.error('❌ Messages container not found for typing indicator');
        return null;
    }
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot-message typing-indicator';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <p><i class="fas fa-ellipsis-h"></i> Thinking...</p>
        </div>
    `;
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    console.log('💭 Added typing indicator');
    return 'typingIndicator';
}

function removeTypingIndicator(id) {
    if (!id) return;
    const indicator = document.getElementById(id);
    if (indicator) {
        indicator.remove();
        console.log('💭 Removed typing indicator');
    }
}

// Cart Functions
async function updateCartCount() {
    try {
        const response = await fetch('/api/cart');
        const data = await response.json();
        
        const totalItems = data.items.reduce((sum, item) => sum + item.quantity, 0);
        
        // Update cart badge
        const cartBadge = document.getElementById('cartBadge');
        if (cartBadge) {
            cartBadge.textContent = totalItems;
            cartBadge.style.display = totalItems > 0 ? 'flex' : 'none';
        }
        
    } catch (error) {
        console.error('❌ Error updating cart count:', error);
    }
}

async function quickAddToCart(itemName) {
    console.log('🛒 Quick adding to cart:', itemName);
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: `add ${itemName}` })
        });
        
        const data = await response.json();
        
        // Update cart count immediately
        updateCartCount();
        
        const displayName = itemName.replace(/-/g, ' ');
        showToast(`${displayName} added to cart!`);
        
    } catch (error) {
        console.error('❌ Add to cart error:', error);
        showToast('Failed to add item to cart', 'error');
    }
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');
    
    if (!toast || !toastMessage) {
        console.error('❌ Toast elements not found');
        return;
    }
    
    toastMessage.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.add('show');
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Debug function
function debugMenuVisibility() {
    const menuCards = document.querySelectorAll('.menu-card');
    console.log('🔍 Debug - Total menu cards:', menuCards.length);
    
    let visibleCount = 0;
    let hiddenCount = 0;
    
    menuCards.forEach((card, index) => {
        const displayStyle = window.getComputedStyle(card).display;
        if (displayStyle === 'none') {
            hiddenCount++;
            console.log(`❌ Card ${index} hidden:`, card.querySelector('.menu-card-title')?.textContent);
        } else {
            visibleCount++;
        }
    });
    
    console.log(`📊 Visible: ${visibleCount}, Hidden: ${hiddenCount}`);
}

// Call this after DOM loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('🎯 DOM fully loaded - checking menu visibility');
    setTimeout(debugMenuVisibility, 1000);
});

console.log('🎉 script.js fully loaded and ready!');