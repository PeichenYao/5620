// Product Details Page JavaScript

// Global variables
let currentProduct = null;
let chatHistory = [];

// Handle Buy Now button
async function handleBuyNow(product) {
    console.log('Buy product:', product);

    // Check if user is logged in
    try {
        const response = await fetch('/api/user-info');
        const data = await response.json();

        if (!data.success) {
            showPurchaseNotification('Please log in to make a purchase.', 'error', () => {
                window.location.href = '/login';
            });
            return;
        }
    } catch (error) {
        showPurchaseNotification('Please log in to make a purchase.', 'error', () => {
            window.location.href = '/login';
        });
        return;
    }

    // Show purchase confirmation modal
    showPurchaseConfirmationModal(product);
}

// Show purchase confirmation modal
function showPurchaseConfirmationModal(product) {
    // Create modal if it doesn't exist
    let modal = document.getElementById('purchaseConfirmModal');
    if (!modal) {
        modal = document.createElement('div');
        modal.id = 'purchaseConfirmModal';
        modal.className = 'purchase-confirm-modal';
        document.body.appendChild(modal);
    }

    const modalHTML = `
        <div class="purchase-confirm-modal-content">
            <div class="purchase-confirm-header">
                <h3><i class="fas fa-shopping-cart"></i> Confirm Purchase</h3>
                <button class="close-btn" onclick="closePurchaseConfirmModal()">&times;</button>
            </div>
            <div class="purchase-confirm-body">
                <div class="purchase-product-info">
                    <h4>${product.title || product.name}</h4>
                    <div class="purchase-details">
                        <p><strong>Price:</strong> ${formatPrice(product.price)}</p>
                        <p><strong>Brand:</strong> ${product.brand || 'Unknown'}</p>
                        <p><strong>Category:</strong> ${product.category || 'N/A'}</p>
                        ${product.rating ? `<p><strong>Rating:</strong> ⭐ ${product.rating}</p>` : ''}
                    </div>
                </div>
                <div class="purchase-actions">
                    <button class="btn-cancel" onclick="closePurchaseConfirmModal()">Cancel</button>
                    <button class="btn-confirm" onclick="confirmPurchase(${product.id})">
                        <i class="fas fa-check"></i> Confirm Purchase
                    </button>
                </div>
            </div>
        </div>
    `;

    modal.innerHTML = modalHTML;
    modal.style.display = 'block';
}

// Close purchase confirmation modal
function closePurchaseConfirmModal() {
    const modal = document.getElementById('purchaseConfirmModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

// Confirm purchase
async function confirmPurchase(productId) {
    // Close confirmation modal
    closePurchaseConfirmModal();

    // Show loading notification
    showPurchaseNotification('Processing your purchase...', 'loading');

    try {
        const purchaseResponse = await fetch(`/api/purchase/${productId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                quantity: 1
            })
        });

        const purchaseData = await purchaseResponse.json();

        if (purchaseData.success) {
            showPurchaseNotification(
                `🎉 Purchase successful! Order ID: ${purchaseData.order_id}`,
                'success'
            );
        } else {
            showPurchaseNotification(
                purchaseData.error || 'Failed to complete purchase. Please try again.',
                'error'
            );
        }
    } catch (error) {
        console.error('Purchase error:', error);
        showPurchaseNotification(
            'An error occurred while processing your purchase. Please try again.',
            'error'
        );
    }
}

// Show purchase notification
function showPurchaseNotification(message, type = 'info', callback = null) {
    // Remove existing notifications
    const existingNotification = document.getElementById('purchaseNotification');
    if (existingNotification) {
        existingNotification.remove();
    }

    // Create notification element
    const notification = document.createElement('div');
    notification.id = 'purchaseNotification';
    notification.className = `purchase-notification ${type}`;

    let icon = '';
    switch(type) {
        case 'success':
            icon = '✅';
            break;
        case 'error':
            icon = '❌';
            break;
        case 'loading':
            icon = '⏳';
            break;
        default:
            icon = 'ℹ️';
    }

    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-icon">${icon}</span>
            <span class="notification-message">${message}</span>
            ${callback ? '<button class="notification-action">OK</button>' : ''}
        </div>
    `;

    // Add click handler if callback provided
    if (callback) {
        const actionBtn = notification.querySelector('.notification-action');
        actionBtn.addEventListener('click', () => {
            notification.remove();
            callback();
        });
    }

    document.body.appendChild(notification);

    // Auto-remove after 5 seconds for success/info messages
    if (type === 'success' || type === 'info') {
        setTimeout(() => {
            if (notification && notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }

    // Remove on click for error messages
    if (type === 'error') {
        notification.addEventListener('click', () => {
            notification.remove();
        });
    }
}

// Handle Ask a Question button
function handleAskQuestion(product) {
    console.log('Ask question about product:', product);
    currentProduct = product;
    chatHistory = []; // Reset chat history for new product
    openChatDialog();
}

// Open chat dialog
function openChatDialog() {
    const modal = document.getElementById('chatDialog');
    modal.style.display = 'block';
    document.getElementById('qaChatInput').focus();

    // Add welcome message with product context
    const welcomeMessage = `Hi! I'm here to help you with questions about **${currentProduct.title || currentProduct.name}**. What would you like to know?`;
    updateWelcomeMessage(welcomeMessage);
}

// Close chat dialog
function closeChatDialog() {
    const modal = document.getElementById('chatDialog');
    modal.style.display = 'none';
    currentProduct = null;
    chatHistory = [];
}

// Update welcome message
function updateWelcomeMessage(message) {
    const messagesContainer = document.getElementById('qaChatMessages');
    const existingWelcome = messagesContainer.querySelector('.welcome-message');
    if (existingWelcome) {
        existingWelcome.querySelector('p').innerHTML = message;
    }
}

// Handle Enter key in QA chat input
function handleQAChatKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Send message
async function sendMessage() {
    const input = document.getElementById('qaChatInput');
    const message = input.value.trim();

    if (!message || !currentProduct) return;

    // Add user message to chat
    addMessageToChat('user', message);
    input.value = '';

    // Show typing indicator
    showTypingIndicator();

    try {
        // Send to backend
        const response = await sendQuestionToBackend(message, currentProduct, chatHistory);

        // Hide typing indicator
        hideTypingIndicator();

        // Add assistant response to chat
        addMessageToChat('assistant', response.response);

        // Update chat history (keep only last 5 pairs)
        updateChatHistory(message, response.response);

    } catch (error) {
        console.error('Error sending message:', error);
        hideTypingIndicator();
        addMessageToChat('assistant', 'Sorry, I encountered an error. Please try again.');
    }
}

// Add message to chat UI
function addMessageToChat(role, content) {
    const messagesContainer = document.getElementById('qaChatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = content;

    messageDiv.appendChild(messageContent);

    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    document.getElementById('qaTypingIndicator').style.display = 'flex';
    const messagesContainer = document.getElementById('qaChatMessages');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Hide typing indicator
function hideTypingIndicator() {
    document.getElementById('qaTypingIndicator').style.display = 'none';
}

// Update chat history (keep last 5 pairs)
function updateChatHistory(userMessage, assistantMessage) {
    chatHistory.push({
        role: 'user',
        content: userMessage
    });
    chatHistory.push({
        role: 'assistant',
        content: assistantMessage
    });

    // Keep only last 5 pairs (10 messages total)
    if (chatHistory.length > 10) {
        chatHistory = chatHistory.slice(-10);
    }
}

// Send question to backend API
async function sendQuestionToBackend(question, product, history) {
    const response = await fetch('/api/product-qa', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            question: question,
            product: product,
            history: history
        })
    });

    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }

    return await response.json();
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('chatDialog');
    if (event.target === modal) {
        closeChatDialog();
    }
}

// Format price helper function
function formatPrice(price) {
    if (!price) return 'Price not available';
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(price);
}

// Handle Get Recommendations button
async function handleGetRecommendations() {
    try {
        // Show loading state on button
        const recommendBtn = document.querySelector('.btn-recommend');
        const originalText = recommendBtn.innerHTML;
        recommendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Getting Recommendations...';
        recommendBtn.disabled = true;

        const response = await fetch('/api/recommendations', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (data.success) {
            if (data.recommendations && data.recommendations.length > 0) {
                showRecommendationModal(data.recommendations, data.keywords, data.message);
            } else {
                alert('No recommendations available yet. Try browsing more products and completing your survey!');
            }
        } else {
            if (data.error && data.error.includes('Not logged in')) {
                alert('Please log in to get personalized recommendations.');
                window.location.href = '/login';
            } else {
                alert(data.error || 'Failed to get recommendations. Please try again.');
            }
        }
    } catch (error) {
        console.error('Recommendations error:', error);
        alert('Network error. Please check your connection and try again.');
    } finally {
        // Restore button state
        const recommendBtn = document.querySelector('.btn-recommend');
        recommendBtn.innerHTML = originalText;
        recommendBtn.disabled = false;
    }
}

// Show recommendations in a modal
function showRecommendationModal(recommendations, keywords, message) {
    // Create modal if it doesn't exist
    let modal = document.getElementById('recommendationsModal');
    if (!modal) {
        modal = document.createElement('div');
        modal.id = 'recommendationsModal';
        modal.className = 'recommendations-modal';
        document.body.appendChild(modal);
    }

    // Generate recommendations HTML
    let recommendationsHTML = `
        <div class="recommendations-modal-content">
            <div class="recommendations-header">
                <h3><i class="fas fa-star"></i> AI Recommendations For You</h3>
                <button class="close-btn" onclick="closeRecommendationsModal()">&times;</button>
            </div>
            <div class="recommendations-body">
    `;

    if (message) {
        recommendationsHTML += `
            <div class="recommendation-message">
                <p><strong>💡 ${message}</strong></p>
                <p><small>Based on your interests: ${keywords.join(', ')}</small></p>
            </div>
        `;
    }

    recommendationsHTML += '<div class="recommendations-grid">';

    recommendations.forEach((product, index) => {
        recommendationsHTML += `
            <div class="recommendation-product-card" onclick="navigateToProduct(${product.id})">
                <div class="recommendation-rank">#${product.ai_rank || (index + 1)}</div>
                <div class="recommendation-product-info">
                    <h4>${product.name}</h4>
                    <p class="recommendation-product-price">$${product.price}</p>
                    <p class="recommendation-product-category">${product.category}</p>
                    ${product.rating ? `<p class="recommendation-product-rating">⭐ ${product.rating}</p>` : ''}
                    ${product.ranking_reason ? `<p class="recommendation-reason"><i class="fas fa-lightbulb"></i> ${product.ranking_reason}</p>` : ''}
                </div>
            </div>
        `;
    });

    recommendationsHTML += `
                </div>
            </div>
        </div>
    `;

    modal.innerHTML = recommendationsHTML;
    modal.style.display = 'block';
}

// Close recommendations modal
function closeRecommendationsModal() {
    const modal = document.getElementById('recommendationsModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

// Navigate to product (for recommendation cards)
function navigateToProduct(productId) {
    window.location.href = `/product/${productId}`;
}

// Add modal styles
const modalStyles = `
    .recommendations-modal {
        display: none;
        position: fixed;
        z-index: 10000;
        left: 0;
        top: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0,0,0,0.5);
        backdrop-filter: blur(5px);
    }

    .recommendations-modal-content {
        background-color: white;
        margin: 5% auto;
        padding: 0;
        border-radius: 15px;
        width: 90%;
        max-width: 900px;
        max-height: 80vh;
        overflow: hidden;
        box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        animation: modalSlideIn 0.3s ease;
    }

    @keyframes modalSlideIn {
        from {
            opacity: 0;
            transform: translateY(-50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .recommendations-header {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 20px 30px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .recommendations-header h3 {
        margin: 0;
        font-size: 1.5rem;
        font-weight: 600;
    }

    .recommendations-header .close-btn {
        background: none;
        border: none;
        color: white;
        font-size: 2rem;
        cursor: pointer;
        opacity: 0.8;
        transition: opacity 0.3s ease;
    }

    .recommendations-header .close-btn:hover {
        opacity: 1;
    }

    .recommendations-body {
        padding: 30px;
        max-height: 60vh;
        overflow-y: auto;
    }

    .recommendation-message {
        background: linear-gradient(135deg, #f093fb20 0%, #f5576c20 100%);
        border: 2px solid #f093fb40;
        color: #333;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }

    .recommendations-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 16px;
    }

    .recommendation-product-card {
        border: 2px solid #e9ecef;
        border-radius: 12px;
        padding: 20px;
        cursor: pointer;
        transition: all 0.3s ease;
        background: white;
        text-align: center;
        position: relative;
    }

    .recommendation-product-card:hover {
        border-color: #f093fb;
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(240, 147, 251, 0.2);
    }

    .recommendation-product-info h4 {
        margin: 0 0 12px 0;
        font-size: 1.1rem;
        font-weight: 600;
        color: #333;
        line-height: 1.4;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }

    .recommendation-product-price {
        margin: 0 0 5px 0;
        font-size: 1.1rem;
        font-weight: 700;
        color: #f5576c;
    }

    .recommendation-product-category {
        margin: 0 0 5px 0;
        font-size: 0.9rem;
        color: #666;
    }

    .recommendation-product-rating {
        margin: 0;
        font-size: 0.9rem;
        color: #666;
    }

    .recommendation-rank {
        position: absolute;
        top: 10px;
        right: 10px;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        width: 35px;
        height: 35px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.9rem;
        box-shadow: 0 4px 12px rgba(240, 147, 251, 0.3);
    }

    .recommendation-reason {
        margin: 8px 0 0 0;
        font-size: 0.85rem;
        color: #666;
        font-style: italic;
        line-height: 1.3;
        padding: 6px 8px;
        background: rgba(240, 147, 251, 0.1);
        border-radius: 6px;
        border-left: 3px solid #f093fb;
    }

    .recommendation-reason i {
        color: #f093fb;
        margin-right: 4px;
    }

    @media (max-width: 768px) {
        .recommendations-modal-content {
            margin: 2% auto;
            width: 95%;
            max-height: 90vh;
        }

        .recommendations-body {
            padding: 20px;
        }

        .recommendations-grid {
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 12px;
        }
    }
`;

// Add styles to head if not already added
if (!document.getElementById('recommendations-modal-styles')) {
    const styleElement = document.createElement('style');
    styleElement.id = 'recommendations-modal-styles';
    styleElement.textContent = modalStyles;
    document.head.appendChild(styleElement);
}

// Handle Complaint button
function handleComplaint() {
    const modal = document.getElementById('complaintModal');
    modal.style.display = 'block';
    document.getElementById('complaintText').focus();
}

// Close complaint modal
function closeComplaintModal() {
    const modal = document.getElementById('complaintModal');
    modal.style.display = 'none';
    document.getElementById('complaintText').value = '';
    updateCharacterCount();
}

// Update character count
function updateCharacterCount() {
    const textarea = document.getElementById('complaintText');
    const charCount = document.getElementById('charCount');
    charCount.textContent = textarea.value.length;
}

// Submit complaint
async function submitComplaint() {
    const complaintText = document.getElementById('complaintText').value.trim();

    if (!complaintText) {
        alert('Please enter your complaint details.');
        return;
    }

    if (!window.currentProduct || !window.currentProduct.id) {
        alert('Product information not available. Please refresh the page and try again.');
        return;
    }

    try {
        // Disable submit button and show loading
        const submitBtn = document.querySelector('.btn-submit');
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = 'Submitting...';
        submitBtn.disabled = true;

        const response = await fetch('/api/complaint', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                product_id: window.currentProduct.id,
                complaint_text: complaintText
            })
        });

        const data = await response.json();

        if (data.success) {
            showComplaintNotification('Complaint submitted successfully! We will review your complaint and take appropriate action.', 'success');
            closeComplaintModal();
        } else {
            showComplaintNotification(data.error || 'Failed to submit complaint. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Complaint submission error:', error);
        showComplaintNotification('An error occurred while submitting your complaint. Please try again.', 'error');
    } finally {
        // Restore submit button
        const submitBtn = document.querySelector('.btn-submit');
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
    }
}

// Document ready function
document.addEventListener('DOMContentLoaded', function() {
    console.log('Product details page loaded');

    // Record page load time for first message detection (Sydney timezone)
    const sydneyTime = new Date(new Date().toLocaleString("en-US", {timeZone: "Australia/Sydney"}));
    window.pageLoadTime = sydneyTime.toISOString();
    window.isFirstMessageAfterPageLoad = false;
    console.log('Page load time recorded (Sydney):', window.pageLoadTime);

  
    // Add character count listener
    const complaintText = document.getElementById('complaintText');
    if (complaintText) {
        complaintText.addEventListener('input', updateCharacterCount);
    }

    // Add QA chat character count listener
    const qaChatInput = document.getElementById('qaChatInput');
    if (qaChatInput) {
        qaChatInput.addEventListener('input', updateChatCharCount);
    }

    // Add merchant chat character count listener
    const merchantChatInput = document.getElementById('merchantChatInput');
    if (merchantChatInput) {
        merchantChatInput.addEventListener('input', updateMerchantChatCharCount);
    }

    // Check user authentication and show/hide complaint button
    checkAuthForComplaintButton();

    // Check user authentication and show/hide chat button
    checkAuthForChatButton();
});

// Show complaint notification
function showComplaintNotification(message, type = 'info') {
    // Remove existing notifications
    const existingNotification = document.getElementById('complaintNotification');
    if (existingNotification) {
        existingNotification.remove();
    }

    // Create notification element
    const notification = document.createElement('div');
    notification.id = 'complaintNotification';
    notification.className = `complaint-notification ${type}`;

    let icon = '';
    switch(type) {
        case 'success':
            icon = '✅';
            break;
        case 'error':
            icon = '❌';
            break;
        default:
            icon = 'ℹ️';
    }

    notification.innerHTML = `
        <div class="complaint-notification-content">
            <span class="complaint-notification-icon">${icon}</span>
            <span class="complaint-notification-message">${message}</span>
        </div>
    `;

    document.body.appendChild(notification);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification && notification.parentNode) {
            notification.remove();
        }
    }, 5000);

    // Remove on click for error messages
    if (type === 'error') {
        notification.addEventListener('click', () => {
            notification.remove();
        });
    }
}

// Check authentication status for complaint button
async function checkAuthForComplaintButton() {
    try {
        const response = await fetch('/api/me');
        const data = await response.json();

        if (data.success && data.user && data.user.user_type === 'customer') {
            // Show complaint button for logged-in customers
            const complaintBtn = document.getElementById('complaintBtn');
            if (complaintBtn) {
                complaintBtn.style.display = 'inline-block';
            }
        }
    } catch (error) {
        console.error('Error checking auth status for complaint button:', error);
    }
}

// Check authentication status for chat button
async function checkAuthForChatButton() {
    try {
        const response = await fetch('/api/me');
        const data = await response.json();

        if (data.success && data.user) {
            // Show chat button for logged-in users
            const chatBtn = document.getElementById('chatBtn');
            if (chatBtn) {
                chatBtn.style.display = 'inline-block';
            }

            // Store current user ID for chat functionality
            window.currentUserId = data.user.user_id;
        }
    } catch (error) {
        console.error('Error checking auth status for chat button:', error);
    }
}

// Close complaint modal when clicking outside
window.addEventListener('click', function(event) {
    const modal = document.getElementById('complaintModal');
    if (event.target === modal) {
        closeComplaintModal();
    }
});

// Chat with Merchant functionality
window.currentChatReceiver = null;
window.currentChatProduct = null;

// Check if there are any messages after page load
async function checkMessagesAfterPageLoad() {
    try {
        console.log('🔍 Checking for messages after page load time:', window.pageLoadTime);

        const response = await fetch(
            `/api/chat/messages/${window.currentChatReceiver.id}` +
            `?product_id=${window.currentChatProduct.id}` +
            `&after_time=${encodeURIComponent(window.pageLoadTime)}`
        );

        const data = await response.json();

        if (data.success) {
            const hasRecentMessages = data.messages.length > 0;
            console.log(`Found ${data.messages.length} messages after page load`);
            return hasRecentMessages;
        } else {
            console.error('Failed to check recent messages:', data.error);
            return false;
        }
    } catch (error) {
        console.error('Error checking recent messages:', error);
        return false;
    }
}

// Open chat with merchant
async function openChatWithMerchant() {
    if (!window.currentProduct) {
        alert('Product information not available. Please refresh the page and try again.');
        return;
    }

    // Check if user is logged in
    try {
        const response = await fetch('/api/me');
        const data = await response.json();

        if (!data.success) {
            alert('Please log in to chat with the robot.');
            window.location.href = '/login';
            return;
        }
    } catch (error) {
        alert('Please log in to chat with the robot.');
        window.location.href = '/login';
        return;
    }

    // Get product owner information
    try {
        const ownerResponse = await fetch(`/api/chat/product-owner/${window.currentProduct.id}`);
        const ownerData = await ownerResponse.json();

        if (!ownerData.success) {
            alert('Could not load merchant information. Please try again.');
            return;
        }

        window.currentChatReceiver = {
            id: ownerData.owner_id,
            username: ownerData.username,
            user_type: ownerData.user_type
        };
        window.currentChatProduct = window.currentProduct;

        // Check if there are messages after page load
        const hasRecentMessages = await checkMessagesAfterPageLoad();
        console.log('Has recent messages after page load:', hasRecentMessages);

        // Set the first message flag - always true for first message after opening chat
        window.isFirstMessageAfterPageLoad = true;
        console.log('Is first message after page load:', window.isFirstMessageAfterPageLoad);

        // Show chat modal
        showChatModal();

        // Load chat history filtered by page load time (Sydney time)
        console.log('Loading chat history (filtered by page load time)...');
        loadChatHistory(window.pageLoadTime);

    } catch (error) {
        console.error('Error getting product owner:', error);
        alert('Could not load merchant information. Please try again.');
    }
}

// Show chat modal
function showChatModal() {
    const modal = document.getElementById('chatModal');

    // Update chat header
    document.getElementById('chatMerchantName').textContent = `Chat with ${window.currentChatReceiver.username}`;
    document.getElementById('chatProductName').textContent = `About: ${window.currentChatProduct.title || window.currentChatProduct.name}`;

    modal.style.display = 'block';
    document.getElementById('merchantChatInput').focus();
}

// Close chat modal
function closeChatModal() {
    const modal = document.getElementById('chatModal');
    modal.style.display = 'none';
    window.currentChatReceiver = null;
    window.currentChatProduct = null;
}

// Load chat history
async function loadChatHistory(afterTime = null) {
    const loadingDiv = document.getElementById('merchantChatLoading');
    const messagesDiv = document.getElementById('merchantChatMessages');

    loadingDiv.style.display = 'block';

    try {
        // Build API URL with optional time filter
        let apiUrl = `/api/chat/messages/${window.currentChatReceiver.id}?product_id=${window.currentChatProduct.id}`;

        // Default to page load time filtering if no specific time provided
        if (afterTime === null && window.pageLoadTime) {
            afterTime = window.pageLoadTime;
        }

        // Add after_time parameter to URL
        if (afterTime) {
            apiUrl += `&after_time=${encodeURIComponent(afterTime)}`;
            console.log('🔍 Loading chat messages after time:', afterTime);
        } else {
            console.log('📚 Loading complete chat history');
        }

        const response = await fetch(apiUrl);
        const data = await response.json();

        loadingDiv.style.display = 'none';

        if (data.success) {
            // Remove AI processing message when loading new messages (AI response arrived)
            removeAIProcessingMessage();
            displayChatMessages(data.messages);
        } else {
            console.error('Failed to load chat history:', data.error);
            showChatError('Failed to load chat history. Please try again.');
        }
    } catch (error) {
        console.error('Error loading chat history:', error);
        loadingDiv.style.display = 'none';
        showChatError('Network error. Please try again.');
    }
}

// Load new messages without clearing existing ones (used after sending messages)
async function loadNewMessages() {
    try {
        const response = await fetch(`/api/chat/messages/${window.currentChatReceiver.id}?product_id=${window.currentChatProduct.id}`);
        const data = await response.json();

        if (data.success) {
            // Remove AI processing message when new messages arrive
            removeAIProcessingMessage();

            // Get current messages in DOM to avoid duplicates
            const existingMessageTexts = new Set();
            const existingMessages = document.querySelectorAll('#merchantChatMessages .message');
            existingMessages.forEach(msg => {
                const content = msg.querySelector('.message-content');
                if (content) {
                    existingMessageTexts.add(content.textContent.trim());
                }
            });

            // Only add messages that don't already exist
            let hasNewMessages = false;
            data.messages.forEach(message => {
                if (!existingMessageTexts.has(message.message_text.trim())) {
                    addChatMessageSync(message);
                    hasNewMessages = true;
                }
            });

            // Scroll to bottom if new messages were added
            if (hasNewMessages) {
                const messagesDiv = document.getElementById('merchantChatMessages');
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }
        } else {
            console.error('Failed to load new messages:', data.error);
        }
    } catch (error) {
        console.error('Error loading new messages:', error);
    }
}

// Display chat messages
function displayChatMessages(messages, preserveExisting = false) {
    const messagesDiv = document.getElementById('merchantChatMessages');

    // If not preserving, clear existing messages (except loading)
    if (!preserveExisting) {
        const loadingDiv = document.getElementById('merchantChatLoading');
        messagesDiv.innerHTML = '';
        if (loadingDiv) {
            messagesDiv.appendChild(loadingDiv);
        }
    }

    if (messages.length === 0) {
        // Show welcome message for new chat (only if no existing messages)
        if (!preserveExisting || messagesDiv.children.length === 0) {
            const welcomeDiv = document.createElement('div');
            welcomeDiv.className = 'welcome-message';
            welcomeDiv.innerHTML = `
                <div class="message-content">
                    <p>👋 Hi! You're now chatting with <strong>${window.currentChatReceiver.username}</strong> about <strong>${window.currentChatProduct.title || window.currentChatProduct.name}</strong>.</p>
                    <p>Type your message below to start the conversation.</p>
                </div>
            `;
            messagesDiv.appendChild(welcomeDiv);
        }
    } else {
        // Display existing messages
        messages.forEach(message => {
            addChatMessageSync(message);
        });
    }

    // Scroll to bottom
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// Add a single chat message to the UI (synchronous version)
function addChatMessageSync(message, currentUserId = null, messageType = 'normal') {
    const messagesDiv = document.getElementById('merchantChatMessages');
    const messageDiv = document.createElement('div');

    // Handle system messages (like auto-replies)
    if (messageType === 'system' || message === null) {
        messageDiv.className = 'message system';

        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.textContent = currentUserId; // currentUserId holds the message text for system messages

        messageDiv.appendChild(messageContent);

        // Add system message styling
        messageDiv.style.backgroundColor = '#f0f8ff';
        messageDiv.style.borderLeft = '4px solid #007bff';
        messageDiv.style.fontStyle = 'italic';

        messagesDiv.appendChild(messageDiv);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
        return;
    }

    // Use provided currentUserId or try to get it
    const isFromCurrentUser = currentUserId ?
        message.sender_id === currentUserId :
        message.sender_id === (window.currentUserId || null);

    messageDiv.className = `message ${isFromCurrentUser ? 'user' : 'other'}`;

    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.textContent = message.message_text;

    messageDiv.appendChild(messageContent);

    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// Add a single chat message to the UI
async function addChatMessage(message) {
    const currentUserId = await getCurrentUserId();
    addChatMessageSync(message, currentUserId);
}


// Get current user ID
async function getCurrentUserId() {
    try {
        const response = await fetch('/api/me');
        const data = await response.json();
        if (data.success && data.user) {
            return data.user.user_id;
        }
    } catch (error) {
        console.error('Error getting current user ID:', error);
    }
    return null;
}

// Handle Enter key in merchant chat input
function handleMerchantChatKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendChatMessage();
    }
}

// Send chat message
async function sendChatMessage() {
    console.log('🔍 sendChatMessage() called');
    const input = document.getElementById('merchantChatInput');
    const messageText = input.value.trim();

    console.log('📝 Input value:', input.value);
    console.log('📝 Message text after trim:', messageText);
    console.log('👤 window.currentChatReceiver:', window.currentChatReceiver);

    if (!messageText || !window.currentChatReceiver) {
        console.log('❌ Early return - messageText:', !!messageText, 'currentChatReceiver:', !!window.currentChatReceiver);
        return;
    }

    // Get current user ID
    console.log('🔐 Getting current user ID...');
    const currentUserId = await getCurrentUserId();
    console.log('🔐 Current user ID:', currentUserId);

    if (!currentUserId) {
        console.log('❌ Early return - No current user ID');
        showChatError('User authentication error. Please refresh the page and try again.');
        return;
    }

    // Clear input
    console.log('🧹 Clearing input field...');
    input.value = '';
    updateMerchantChatCharCount();
    console.log('✅ Input field cleared');

    // Show loading state
    const sendBtn = document.getElementById('merchantChatSendBtn');
    const originalHTML = sendBtn.innerHTML;
    sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    sendBtn.disabled = true;
    console.log('🔄 Loading state activated');

    // Immediately show the user's message in the chat for better UX
    const messagesDiv = document.getElementById('merchantChatMessages');
    const userMessageDiv = document.createElement('div');
    userMessageDiv.className = 'message user';
    userMessageDiv.innerHTML = `<div class="message-content">${messageText}</div>`;
    messagesDiv.appendChild(userMessageDiv);

    // Scroll to bottom to show the new message
    messagesDiv.scrollTop = messagesDiv.scrollHeight;

    console.log('🚀 Sending message with is_first_message_after_page_load:', window.isFirstMessageAfterPageLoad);

    try {
        const response = await fetch('/api/chat/send', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                receiver_id: window.currentChatReceiver.id,
                message_text: messageText,
                product_id: window.currentChatProduct.id,
                is_first_message_after_page_load: window.isFirstMessageAfterPageLoad || false
            })
        });

        const data = await response.json();

        if (data.success) {
            // Message sent successfully
            console.log('✅ Message sent successfully');

            // Show AI processing message for first message after page load
            if (window.isFirstMessageAfterPageLoad) {
                showAIProcessingMessage();
                window.isFirstMessageAfterPageLoad = false;
                console.log('🔄 Reset first message flag after successful send');
            }

            // Check if this might be a follow-up message that needs human agent escalation
            // Only check for follow-ups if it's not the first message after page load
            if (!window.isFirstMessageAfterPageLoad && await checkIfNeedsFollowUpAnalysis()) {
                console.log('🔍 Analyzing follow-up message for human agent escalation...');
                await analyzeFollowUpMessage(messageText);
            }

            // Load new messages without clearing existing ones
            await loadNewMessages();

            // Start polling for AI replies (AI responses may take a few seconds)
            startPollingForAIReplies();
        } else {
            console.error('Failed to send message:', data.error);
            showChatError('Failed to send message: ' + data.error);
            // Remove the optimistically added message if send failed
            userMessageDiv.remove();
        }
    } catch (error) {
        console.error('Error sending message:', error);
        showChatError('Network error. Please try again.');
        // Remove the optimistically added message if send failed
        userMessageDiv.remove();
    } finally {
        // Restore button state
        sendBtn.innerHTML = originalHTML;
        sendBtn.disabled = false;
    }
}

// Remove last message (used when message fails to send)
function removeLastMessage() {
    const messagesDiv = document.getElementById('merchantChatMessages');
    const lastMessage = messagesDiv.querySelector('.message:last-child');
    if (lastMessage) {
        lastMessage.remove();
    }
}

// Show AI processing message
function showAIProcessingMessage() {
    const messagesDiv = document.getElementById('merchantChatMessages');
    const processingDiv = document.createElement('div');
    processingDiv.className = 'message other ai-processing';
    processingDiv.id = 'aiProcessingMessage';

    processingDiv.innerHTML = `
        <div class="message-content">
            <div class="ai-processing-indicator">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
                <span class="ai-processing-text">🤖 AI is analyzing your message and generating a response...</span>
            </div>
        </div>
        <style>
            .ai-processing-indicator {
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 8px 0;
            }

            .typing-dots {
                display: flex;
                gap: 4px;
            }

            .typing-dots span {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                background-color: #6c757d;
                animation: typing 1.4s infinite ease-in-out;
            }

            .typing-dots span:nth-child(1) {
                animation-delay: -0.32s;
            }

            .typing-dots span:nth-child(2) {
                animation-delay: -0.16s;
            }

            @keyframes typing {
                0%, 80%, 100% {
                    transform: scale(0.8);
                    opacity: 0.5;
                }
                40% {
                    transform: scale(1);
                    opacity: 1;
                }
            }

            .ai-processing-text {
                color: #6c757d;
                font-style: italic;
                font-size: 0.9em;
            }

            .ai-processing {
                animation: fadeIn 0.3s ease-in;
            }

            @keyframes fadeIn {
                from {
                    opacity: 0;
                    transform: translateY(10px);
                }
                to {
                    opacity: 0.9;
                    transform: translateY(0);
                }
            }
        </style>
    `;

    // Add CSS styling for the AI processing message
    processingDiv.style.cssText = `
        margin: 10px 0;
        opacity: 0.9;
        font-style: italic;
    `;

    messagesDiv.appendChild(processingDiv);

    // Scroll to bottom to show the processing message
    messagesDiv.scrollTop = messagesDiv.scrollHeight;

    console.log('🤖 AI processing message displayed');

    // Auto-remove after 30 seconds (fallback timeout)
    setTimeout(() => {
        const element = document.getElementById('aiProcessingMessage');
        if (element) {
            element.remove();
            console.log('⏰ AI processing message removed (timeout)');
        }
    }, 30000);
}

// Remove AI processing message (called when AI response arrives)
function removeAIProcessingMessage() {
    const processingMessage = document.getElementById('aiProcessingMessage');
    if (processingMessage) {
        processingMessage.remove();
        console.log('✅ AI processing message removed');
    }
}

// Show chat error message
function showChatError(message) {
    const messagesDiv = document.getElementById('merchantChatMessages');
    const errorDiv = document.createElement('div');
    errorDiv.className = 'chat-error-message';
    errorDiv.textContent = message;
    errorDiv.style.cssText = `
        background: #f8d7da;
        color: #721c24;
        padding: 10px;
        border-radius: 8px;
        margin: 10px 0;
        border: 1px solid #f5c6cb;
    `;

    messagesDiv.appendChild(errorDiv);

    // Remove error message after 5 seconds
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.remove();
        }
    }, 5000);
}

// Update chat character count
function updateChatCharCount() {
    const input = document.getElementById('chatInput');
    const charCount = document.getElementById('charCount');
    if (input && charCount) {
        charCount.textContent = input.value.length;
    }
}

// Update merchant chat character count
function updateMerchantChatCharCount() {
    const input = document.getElementById('merchantChatInput');
    const charCount = document.getElementById('merchantCharCount');
    if (input && charCount) {
        charCount.textContent = input.value.length;
    }
}

// Close chat modal when clicking outside
window.addEventListener('click', function(event) {
    const modal = document.getElementById('chatModal');
    if (event.target === modal) {
        closeChatModal();
    }
});

// Merchant Chat List functionality
let currentConversations = [];

// Open merchant chat list
async function openMerchantChatList() {
    const modal = document.getElementById('merchantChatListModal');
    modal.style.display = 'block';

    // Load conversations
    await loadConversations();
}

// Close merchant chat list
function closeMerchantChatList() {
    const modal = document.getElementById('merchantChatListModal');
    modal.style.display = 'none';
    currentConversations = [];
}

// Load conversations
async function loadConversations() {
    const loadingDiv = document.getElementById('chatListLoading');
    const containerDiv = document.getElementById('chatListContainer');

    loadingDiv.style.display = 'flex';
    containerDiv.style.display = 'none';

    try {
        const response = await fetch('/api/chat/conversations');
        const data = await response.json();

        loadingDiv.style.display = 'none';

        if (data.success) {
            currentConversations = data.conversations;
            displayConversations();
        } else {
            console.error('Failed to load conversations:', data.error);
            showChatListError('Failed to load conversations. Please try again.');
        }
    } catch (error) {
        console.error('Error loading conversations:', error);
        loadingDiv.style.display = 'none';
        showChatListError('Network error. Please try again.');
    }
}

// Display conversations
function displayConversations() {
    const containerDiv = document.getElementById('chatListContainer');

    if (currentConversations.length === 0) {
        containerDiv.innerHTML = `
            <div class="no-conversations">
                <div class="no-conversations-icon">💬</div>
                <div class="no-conversations-text">No conversations yet</div>
                <div class="no-conversations-subtext">Start chatting with merchants from product pages!</div>
            </div>
        `;
    } else {
        let conversationsHTML = '';
        currentConversations.forEach(conversation => {
            const avatarLetter = conversation.other_user_name.charAt(0).toUpperCase();
            const timeAgo = formatTimeAgo(conversation.last_message_time);

            conversationsHTML += `
                <div class="chat-conversation-item" onclick="openConversation(${conversation.other_user_id}, ${conversation.product_id})">
                    <div class="chat-conversation-avatar">${avatarLetter}</div>
                    <div class="chat-conversation-content">
                        <div class="chat-conversation-name">${conversation.other_user_name}</div>
                        ${conversation.product_name ? `<div class="chat-conversation-product">📦 ${conversation.product_name}</div>` : ''}
                        <div class="chat-conversation-last-message">
                            ${conversation.last_message || 'Start a conversation...'}
                            <span class="chat-conversation-time">${timeAgo}</span>
                        </div>
                    </div>
                </div>
            `;
        });

        containerDiv.innerHTML = conversationsHTML;
    }

    containerDiv.style.display = 'block';
}

// Format time ago
function formatTimeAgo(timestamp) {
    if (!timestamp) return '';

    // Convert to Sydney timezone for both date and current time
    const date = new Date(new Date(timestamp).toLocaleString("en-US", {timeZone: "Australia/Sydney"}));
    const now = new Date(new Date().toLocaleString("en-US", {timeZone: "Australia/Sydney"}));
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;

    return date.toLocaleDateString('en-AU', { timeZone: 'Australia/Sydney' });
}

// Open conversation from list
async function openConversation(otherUserId, productId) {
    // Close the list modal
    closeMerchantChatList();

    // Find conversation details
    const conversation = currentConversations.find(c => c.other_user_id === otherUserId && c.product_id === productId);
    if (!conversation) {
        console.error('Conversation not found');
        return;
    }

    // Set up chat variables
    window.currentChatReceiver = {
        id: conversation.other_user_id,
        username: conversation.other_user_name,
        user_type: 'merchant' // Assuming all conversations are with merchants
    };

    window.currentChatProduct = {
        id: conversation.product_id,
        name: conversation.product_name || 'Product'
    };

    // Show chat modal
    showChatModal();

    // Load chat history
    loadChatHistory();
}

// Show chat list error
function showChatListError(message) {
    const containerDiv = document.getElementById('chatListContainer');
    containerDiv.innerHTML = `
        <div class="chat-error-message" style="
            background: #f8d7da;
            color: #721c24;
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
            border: 1px solid #f5c6cb;
            text-align: center;
        ">
            ${message}
        </div>
    `;
    containerDiv.style.display = 'block';
}

// Close chat list modal when clicking outside
window.addEventListener('click', function(event) {
    const modal = document.getElementById('merchantChatListModal');
    if (event.target === modal) {
        closeMerchantChatList();
    }
});

// AI Reply Polling System
let aiReplyPollingInterval = null;
let lastMessageCount = 0;

function startPollingForAIReplies() {
    // Clear any existing polling
    stopPollingForAIReplies();

    console.log('🔄 Starting to poll for AI replies...');

    // Get initial message count
    const currentMessages = document.querySelectorAll('#merchantChatMessages .message').length;
    lastMessageCount = currentMessages;

    // Poll every 2 seconds for up to 30 seconds (AI should respond within this time)
    let pollCount = 0;
    const maxPolls = 15; // 15 polls * 2 seconds = 30 seconds

    aiReplyPollingInterval = setInterval(async () => {
        pollCount++;

        try {
            await loadNewMessages();

            // Check if new messages were added
            const currentMessages = document.querySelectorAll('#merchantChatMessages .message').length;
            if (currentMessages > lastMessageCount) {
                console.log('✅ New AI reply detected!');
                stopPollingForAIReplies();
                return;
            }

            // Stop polling after max attempts
            if (pollCount >= maxPolls) {
                console.log('⏰ Polling timeout - AI may still be processing');
                stopPollingForAIReplies();
                showChatError('AI is taking longer than expected to respond. Please check back later.');
            }

        } catch (error) {
            console.error('Error polling for AI replies:', error);
            if (pollCount >= 3) { // Stop after a few errors
                stopPollingForAIReplies();
            }
        }
    }, 2000); // Poll every 2 seconds
}

function stopPollingForAIReplies() {
    if (aiReplyPollingInterval) {
        clearInterval(aiReplyPollingInterval);
        aiReplyPollingInterval = null;
        console.log('⏹️ Stopped polling for AI replies');
    }
}

// Stop polling when chat modal is closed
const originalCloseChatModal = closeChatModal;
closeChatModal = function() {
    stopPollingForAIReplies();
    originalCloseChatModal();
};



// Check if the current message might be a follow-up that needs analysis
async function checkIfNeedsFollowUpAnalysis() {
    try {
        // Get recent messages to check if there was an AI logistics response
        const response = await fetch(
            `/api/chat/messages/${window.currentChatReceiver.id}` +
            `?product_id=${window.currentChatProduct.id}` +
            `&limit=10`  // Get last 10 messages
        );

        const data = await response.json();
        if (!data.success || data.messages.length < 2) {
            return false; // Not enough messages to be a follow-up
        }

        // Check if the previous message was an automated logistics response
        const recentMessages = data.messages;
        const lastMessage = recentMessages[recentMessages.length - 1];

        // Look for automated logistics responses in the last few messages
        for (let i = recentMessages.length - 2; i >= Math.max(0, recentMessages.length - 5); i--) {
            const message = recentMessages[i];
            if (message.sender_id !== window.currentChatUser?.id) { // Message from merchant/AI
                const messageText = message.message_text.toLowerCase();

                // Check if this looks like an automated logistics response
                const isLogisticsResponse =
                    messageText.includes('tracking information') ||
                    messageText.includes('latest update') ||
                    messageText.includes('your order') ||
                    messageText.includes('delivery') ||
                    messageText.includes('package') ||
                    messageText.includes('shipping') ||
                    messageText.includes('estimated delivery') ||
                    messageText.includes('carrier') ||
                    messageText.includes('track') ||
                    (messageText.includes('order') && messageText.includes('status'));

                if (isLogisticsResponse) {
                    console.log('🤖 Detected previous AI logistics response, checking if follow-up needs analysis');
                    return true;
                }
            }
        }

        return false;
    } catch (error) {
        console.error('Error checking follow-up analysis:', error);
        return false;
    }
}

// Analyze follow-up message for emotion and urgency
async function analyzeFollowUpMessage(messageText) {
    try {
        // First get the conversation ID
        const conversationId = await getConversationId();
        if (!conversationId) {
            console.error('Could not get conversation ID for follow-up analysis');
            return;
        }

        const response = await fetch('/api/analyze-followup', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message_text: messageText,
                conversation_id: conversationId
            })
        });

        const data = await response.json();
        if (data.success) {
            console.log('🎭 Follow-up analysis result:', data.emotion_analysis);

            if (data.requires_human_agent) {
                console.log('🚨 Follow-up requires human agent escalation');

                // Show the human agent connection message (as system/bot message)
                if (data.auto_response) {
                    addChatMessageSync(null, data.auto_response, 'system');
                }

                // Show notification to user
                showChatNotification('A human agent will be joining the chat shortly.');
            }
        }
    } catch (error) {
        console.error('Error analyzing follow-up message:', error);
    }
}

// Get conversation ID for current chat
async function getConversationId() {
    try {
        const response = await fetch('/api/chat/conversation-id', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                receiver_id: window.currentChatReceiver.id,
                product_id: window.currentChatProduct.id
            })
        });

        const data = await response.json();
        if (data.success) {
            return data.conversation_id;
        }
        return null;
    } catch (error) {
        console.error('Error getting conversation ID:', error);
        return null;
    }
}

// Show chat notification
function showChatNotification(message) {
    const messagesDiv = document.getElementById('merchantChatMessages');
    const notificationDiv = document.createElement('div');
    notificationDiv.className = 'chat-notification';
    notificationDiv.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-info-circle"></i>
            <span>${message}</span>
        </div>
    `;

    messagesDiv.appendChild(notificationDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;

    // Auto-remove notification after 5 seconds
    setTimeout(() => {
        if (notificationDiv.parentNode) {
            notificationDiv.remove();
        }
    }, 5000);
}

