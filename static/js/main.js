// DOM elements
const searchForm = document.getElementById('searchForm');
const searchInput = document.getElementById('searchInput');
const imageInput = document.getElementById('imageInput');
const imageButton = document.getElementById('imageButton');
const loadingSpinner = document.getElementById('loadingSpinner');
const searchResults = document.getElementById('searchResults');
const resultsList = document.getElementById('resultsList');
const errorMessage = document.getElementById('errorMessage');
const searchButton = document.getElementById('searchButton');
const recommendationButton = document.getElementById('recommendationButton');

// Right recommendation elements
const rightRecommendButton = document.getElementById('rightRecommendButton');
const recommendationModal = document.getElementById('recommendationModal');
const recommendationModalBody = document.getElementById('recommendationModalBody');

// Random products modal elements
const randomProductsModal = document.getElementById('randomProductsModal');
const randomProductsModalBody = document.getElementById('randomProductsModalBody');
const showRandomProductsPopupBtn = document.getElementById('showRandomProductsPopupBtn');

// Random products elements (may not exist in current HTML)
const randomProductsSection = document.getElementById('randomProductsSection');
const randomProducts = document.getElementById('randomProducts');

// Results display elements
const resultsTitle = document.getElementById('resultsTitle');
const searchMeta = document.getElementById('searchMeta');
const searchStrategy = document.getElementById('searchStrategy');
const keyFactors = document.getElementById('keyFactors');

// API endpoint
const API_BASE_URL = window.location.origin;
const NATURAL_SEARCH_ENDPOINT = `${API_BASE_URL}/api/natural-search`;
const IMAGE_SEARCH_ENDPOINT = `${API_BASE_URL}/api/image-search`;
const RANDOM_PRODUCTS_ENDPOINT = `${API_BASE_URL}/api/random-products`;
const RECOMMENDATIONS_ENDPOINT = `${API_BASE_URL}/api/recommendations`;

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    searchForm.addEventListener('submit', handleSearch);
    imageButton.addEventListener('click', handleImageUpload);
    imageInput.addEventListener('change', handleImageSelection);

    if (recommendationButton) {
        recommendationButton.addEventListener('click', handleRecommendations);
    }

    if (rightRecommendButton) {
        rightRecommendButton.addEventListener('click', handleRightRecommendations);
    }

    // Reset to homepage when search input is cleared
    searchInput.addEventListener('input', (e) => {
        if (!e.target.value.trim()) {
            resetToHomePage();
        }
    });

    // loadRandomProducts(); // Disabled - random products are only shown in modal

    // Initially hide featured products (collapsible)
    // setTimeout(() => {
    //     randomProductsSection.classList.add('hidden');
    // }, 1000); // Hide after 1 second to allow loading
});

// Handle image upload button click
function handleImageUpload() {
    imageInput.click();
}

// Handle image selection
async function handleImageSelection(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Validate file type
    if (!file.type.startsWith('image/')) {
        showError('Please select an image file');
        return;
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        showError('Image size must be less than 10MB');
        return;
    }

    await performImageSearch(file);
}

// Handle search form submission - AI Natural Search only
async function handleSearch(event) {
    event.preventDefault();

    const query = searchInput.value.trim();
    if (!query) {
        showError('Please describe what you\'re looking for');
        return;
    }

    await performNaturalSearch(query);
}

// Show product details (could be expanded to show modal)
function showProductDetails(product) {
    console.log('Product clicked:', product);
    // For now, show an alert with product details. In a real application, this would navigate to a product page
    const details = `
Product: ${product.title || product.name}
Brand: ${product.brand || 'Unknown'}
Category: ${product.category || 'N/A'}
Price: ${formatPrice(product.price)}
${product.rating ? `Rating: ${product.rating}/5 (${product.rating_count} reviews)` : ''}
${product.description ? `Description: ${product.description.substring(0, 200)}...` : ''}

In a real application, this would navigate to a dedicated product page with more details and purchasing options.
    `.trim();

    alert(details);
}

// Reset view to show featured products
function resetToHomePage() {
    hideResults();
    hideError();
    searchInput.value = '';
    // randomProductsSection.classList.remove('hidden'); // Disabled - section doesn't exist
}

// UI Helper Functions
function showLoading(message = 'AI is analyzing your request...') {
    loadingSpinner.classList.remove('hidden');
    loadingSpinner.querySelector('p').textContent = message;
    hideResults();
}

function hideLoading() {
    loadingSpinner.classList.add('hidden');
}

function showResults() {
    searchResults.classList.remove('hidden');
}

function hideResults() {
    searchResults.classList.add('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
    hideResults();
}

function hideError() {
    errorMessage.classList.add('hidden');
}

function showNoResults() {
    resultsList.innerHTML = `
        <div class="no-results-container">
            <div class="no-results-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                </svg>
            </div>
            <h3>No matched product</h3>
            <p>Try different keywords or browse our catalog</p>
        </div>
    `;

    // Hide featured products section when showing no results
    // randomProductsSection.classList.add('hidden'); // Disabled - section doesn't exist

    // Update results header
    resultsTitle.textContent = 'Search Results';
    searchMeta.classList.add('hidden');

    // Show results section
    searchResults.classList.remove('hidden');
    hideError();
}

function showNoResultsWithFeatures(data) {
    const imageFeatures = data.image_features || {};
    const keyFactors = data.key_factors || [];

    // Build features display
    let featuresHtml = '';

    if (imageFeatures.product_type && imageFeatures.product_type !== 'unknown') {
        featuresHtml += `<div class="feature-item"><strong>Product Type:</strong> ${imageFeatures.product_type}</div>`;
    }

    if (imageFeatures.main_colors && imageFeatures.main_colors.length > 0 && imageFeatures.main_colors[0] !== 'unknown') {
        featuresHtml += `<div class="feature-item"><strong>Colors:</strong> ${imageFeatures.main_colors.join(', ')}</div>`;
    }

    if (imageFeatures.material && imageFeatures.material !== 'unknown') {
        featuresHtml += `<div class="feature-item"><strong>Material:</strong> ${imageFeatures.material}</div>`;
    }

    if (imageFeatures.style && imageFeatures.style !== 'unknown') {
        featuresHtml += `<div class="feature-item"><strong>Style:</strong> ${imageFeatures.style}</div>`;
    }

    if (imageFeatures.key_features && imageFeatures.key_features.length > 0 && imageFeatures.key_features[0] !== 'unknown') {
        featuresHtml += `<div class="feature-item"><strong>Features:</strong> ${imageFeatures.key_features.join(', ')}</div>`;
    }

    if (imageFeatures.search_keywords && imageFeatures.search_keywords.length > 0) {
        featuresHtml += `<div class="feature-item"><strong>Search Terms:</strong> ${imageFeatures.search_keywords.join(', ')}</div>`;
    }

    resultsList.innerHTML = `
        <div class="no-results-with-features">
            <div class="no-results-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                </svg>
            </div>
            <h3>No matched product found</h3>
            <p>But we analyzed your image and found these features:</p>

            ${featuresHtml ? `
                <div class="image-features-container">
                    <div class="image-features">
                        ${featuresHtml}
                    </div>
                </div>
            ` : `
                <div class="image-features-container">
                    <p>Image analysis completed, but specific features couldn't be identified.</p>
                </div>
            `}

            <div class="no-results-tips">
                <h4>Tips:</h4>
                <ul>
                    <li>Try a clearer photo with better lighting</li>
                    <li>Include more of the product in the frame</li>
                    <li>Try searching with text descriptions instead</li>
                </ul>
            </div>
        </div>
    `;

    // Hide featured products section when showing no results
    // randomProductsSection.classList.add('hidden'); // Disabled - section doesn't exist

    // Update results header for image search
    resultsTitle.textContent = 'Visual Search Results';

    // Show search metadata if available
    if (data.search_strategy || keyFactors.length > 0) {
        searchMeta.classList.remove('hidden');
        searchStrategy.textContent = `Search Strategy: ${data.search_strategy || 'AI-powered visual analysis'}`;

        if (keyFactors.length > 0) {
            keyFactors.innerHTML = `
                <strong>Detected Features:</strong>
                <div class="factors-list">
                    ${keyFactors.map(factor => `<span class="factor-tag">${factor}</span>`).join('')}
                </div>
            `;
        }
    } else {
        searchMeta.classList.add('hidden');
    }

    // Show results section
    searchResults.classList.remove('hidden');
    hideError();
}

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Convert image to base64
function convertImageToBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// Perform image search API call
async function performImageSearch(file) {
    try {
        showLoading('AI is analyzing your image...');
        hideError();

        // Convert image to base64
        const base64Image = await convertImageToBase64(file);

        const response = await fetch(IMAGE_SEARCH_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                image_data: base64Image
            }),
            signal: AbortSignal.timeout(45000) // 45 second timeout for image processing
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        displayImageSearchResults(data);
    } catch (error) {
        console.error('Image search error:', error);
        if (error.name === 'AbortError') {
            showError('Image search timeout. Please try again.');
        } else {
            showError('Image search failed. Please try again later.');
        }
    } finally {
        hideLoading();
        // Clear the file input
        imageInput.value = '';
    }
}

// Display image search results
function displayImageSearchResults(data) {
    if (!data.success) {
        // Check if this is a "no products found" situation, not an actual error
        if (data.error === 'no_products_found' || data.message === 'No similar products found in our catalog') {
            showNoResultsWithFeatures(data);
            return;
        } else {
            showError(data.message || 'Image search failed. Please try again.');
            return;
        }
    }

    if (!data.results || data.results.length === 0) {
        showNoResultsWithFeatures(data);
        return;
    }

    resultsList.innerHTML = '';

    // Hide featured products section
    // randomProductsSection.classList.add('hidden'); // Disabled - section doesn't exist

    // Update results header for image search
    resultsTitle.textContent = 'Visual Search Results';
    if (data.search_strategy || data.key_factors) {
        searchMeta.classList.remove('hidden');
        searchStrategy.textContent = `Search Strategy: ${data.search_strategy || 'AI-powered visual matching'}`;

        if (data.key_factors && data.key_factors.length > 0) {
            keyFactors.innerHTML = `
                <strong>Detected Features:</strong>
                <div class="factors-list">
                    ${data.key_factors.map(factor => `<span class="factor-tag">${factor}</span>`).join('')}
                </div>
            `;
        }
    } else {
        searchMeta.classList.add('hidden');
    }

    // Display results with relevance scores and reasoning
    data.results.forEach((result, index) => {
        const resultCard = createImageSearchResultCard(result, index + 1);
        resultsList.appendChild(resultCard);
    });

    searchResults.classList.remove('hidden');
}

// Create image search result card element
function createImageSearchResultCard(result, rank) {
    const card = document.createElement('div');
    card.className = 'product-card ai-result-card image-search-result';

    const relevanceScore = result.score || 0;
    const reasoning = result.reasoning || '';
    const product = result.product || {};

    // Product image
    if (product.image_url) {
        const image = document.createElement('img');
        image.className = 'product-image';
        image.src = product.image_url;
        image.alt = product.name || 'Product image';
        image.loading = 'lazy';

        // Handle image errors
        image.onerror = function() {
            this.style.display = 'none';
        };

        card.appendChild(image);
    }

    // Header with rank and relevance score
    const header = document.createElement('div');
    header.className = 'result-header';
    header.innerHTML = `
        <div class="rank-badge">#${rank}</div>
        <div class="relevance-score">
            <span class="score-label">Visual Match:</span>
            <span class="score-value">${Math.round(relevanceScore * 100)}%</span>
        </div>
    `;
    card.appendChild(header);

    // Product information
    const title = document.createElement('h3');
    title.className = 'product-title';
    title.textContent = product.title || product.name || 'Product';

    const description = document.createElement('p');
    description.className = 'product-description';
    description.textContent = product.description || 'No description available.';

    const details = document.createElement('div');
    details.className = 'product-details';

    const price = document.createElement('div');
    price.className = 'product-price';
    price.textContent = product.price ? `$${product.price}` : 'Price not available';

    const brand = document.createElement('div');
    brand.className = 'product-brand';
    brand.textContent = product.brand || '';

    const category = document.createElement('div');
    category.className = 'product-category';
    category.textContent = product.category || '';

    details.appendChild(price);
    if (product.brand) details.appendChild(brand);
    if (product.category) details.appendChild(category);

    card.appendChild(title);
    card.appendChild(description);
    card.appendChild(details);

    // AI reasoning for visual match
    if (reasoning) {
        const reasoningDiv = document.createElement('div');
        reasoningDiv.className = 'ai-reasoning visual-reasoning';
        reasoningDiv.innerHTML = `
            <div class="reasoning-label">
                <svg class="ai-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                </svg>
                Visual Match Analysis:
            </div>
            <div class="reasoning-text">${reasoning}</div>
        `;
        card.appendChild(reasoningDiv);
    }

    // Add click event for product details
    card.addEventListener('click', () => {
        showProductDetails(product);
    });

    return card;
}

// Format price
function formatPrice(price) {
    if (!price) return 'Price not available';
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(price);
}

// Truncate text
function truncateText(text, maxLength = 150) {
    if (text.length <= maxLength) return text;
    return text.substr(0, maxLength) + '...';
}

// Perform natural language search API call
async function performNaturalSearch(query) {
    try {
        console.log('🚀 Starting performNaturalSearch...');
        console.log('📍 Query:', query);
        console.log('📍 NATURAL_SEARCH_ENDPOINT:', NATURAL_SEARCH_ENDPOINT);

        showLoading('AI is analyzing your request...');
        hideError();

        console.log('📡 Sending fetch request...');
        const response = await fetch(NATURAL_SEARCH_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query }),
            signal: AbortSignal.timeout(30000) // 30 second timeout for AI processing
        });

        console.log('📡 Response received:', {
            status: response.status,
            statusText: response.statusText,
            ok: response.ok,
            headers: Object.fromEntries(response.headers.entries())
        });

        if (!response.ok) {
            console.error('❌ Response not OK:', response);
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        console.log('✅ Parsing JSON response...');
        const data = await response.json();
        console.log('✅ Data received:', data);
        displayNaturalSearchResults(data);
    } catch (error) {
        console.error('❌ Natural search error:', error);
        console.error('❌ Error details:', {
            name: error.name,
            message: error.message,
            stack: error.stack
        });
        if (error.name === 'AbortError') {
            showError('AI search timeout. Please try again.');
        } else {
            showError('AI search failed. Please try again later.');
        }
    } finally {
        console.log('🏁 performNaturalSearch completed');
        hideLoading();
    }
}

// Display natural language search results
function displayNaturalSearchResults(data) {
    if (!data.success) {
        showError(data.message || 'AI search failed. Please try again.');
        return;
    }

    if (!data.results || data.results.length === 0) {
        showNoResults();
        return;
    }

    resultsList.innerHTML = '';

    // Hide featured products section for any search results
    // randomProductsSection.classList.add('hidden'); // Disabled - section doesn't exist

    // Update results header with search metadata
    resultsTitle.textContent = 'AI Search Results';
    if (data.search_strategy || data.key_factors) {
        searchMeta.classList.remove('hidden');
        searchStrategy.textContent = `Search Strategy: ${data.search_strategy || 'AI-powered matching'}`;

        if (data.key_factors && data.key_factors.length > 0) {
            keyFactors.innerHTML = `
                <strong>Key Factors:</strong>
                <div class="factors-list">
                    ${data.key_factors.map(factor => `<span class="factor-tag">${factor}</span>`).join('')}
                </div>
            `;
        }
    } else {
        searchMeta.classList.add('hidden');
    }

    // Display results with relevance scores and reasoning
    data.results.forEach((result, index) => {
        const resultCard = createNaturalSearchResultCard(result, index + 1);
        resultsList.appendChild(resultCard);
    });

    searchResults.classList.remove('hidden');
}

// Create natural search result card element
function createNaturalSearchResultCard(result, rank) {
    const card = document.createElement('div');
    card.className = 'product-card ai-result-card';

    const relevanceScore = result.relevance_score || 0;
    const reasoning = result.reasoning || '';
    const product = result.product || {};

    // Product image
    if (product.image_url) {
        const image = document.createElement('img');
        image.className = 'product-image';
        image.src = product.image_url;
        image.alt = product.name || 'Product image';
        image.loading = 'lazy';

        // Handle image errors
        image.onerror = function() {
            this.style.display = 'none';
        };

        card.appendChild(image);
    }

    // Header with rank and relevance score
    const header = document.createElement('div');
    header.className = 'result-header';
    header.innerHTML = `
        <div class="rank-badge">#${rank}</div>
        <div class="relevance-score">
            <span class="score-label">Match:</span>
            <span class="score-value">${Math.round(relevanceScore * 100)}%</span>
        </div>
    `;
    card.appendChild(header);

    // Product information
    const title = document.createElement('h3');
    title.className = 'product-title';
    title.textContent = product.title || product.name || 'Product';

    const description = document.createElement('p');
    description.className = 'product-description';
    description.textContent = product.description || 'No description available.';

    const details = document.createElement('div');
    details.className = 'product-details';

    const price = document.createElement('div');
    price.className = 'product-price';
    price.textContent = product.price ? `$${product.price}` : 'Price not available';

    const brand = document.createElement('div');
    brand.className = 'product-brand';
    brand.textContent = product.brand || '';

    const category = document.createElement('div');
    category.className = 'product-category';
    category.textContent = product.category || '';

    details.appendChild(price);
    if (product.brand) details.appendChild(brand);
    if (product.category) details.appendChild(category);

    card.appendChild(title);
    card.appendChild(description);
    card.appendChild(details);

    // AI reasoning
    if (reasoning) {
        const reasoningDiv = document.createElement('div');
        reasoningDiv.className = 'ai-reasoning';
        reasoningDiv.innerHTML = `
            <div class="reasoning-label">
                <svg class="ai-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                </svg>
                Why this matches:
            </div>
            <div class="reasoning-text">${reasoning}</div>
        `;
        card.appendChild(reasoningDiv);
    }

    // Add click event for product details
    card.addEventListener('click', () => {
        showProductDetails(product);
    });

    return card;
}

// Load random products for homepage
async function loadRandomProducts() {
    const button = document.getElementById('showRandomProductsBtn');

    try {
        // Show loading state
        if (button) {
            button.disabled = true;
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> <span>Loading...</span>';
        }

        // Show loading spinner in products area
        randomProducts.innerHTML = `
            <div class="loading">
                <div class="spinner"></div>
                <p>Loading amazing products...</p>
            </div>
        `;

        const response = await fetch(`${RANDOM_PRODUCTS_ENDPOINT}?limit=8`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        if (data.success && data.products) {
            displayRandomProducts(data.products);
        } else {
            throw new Error('No products returned');
        }
    } catch (error) {
        console.error('Error loading random products:', error);
        randomProducts.innerHTML = `
            <div class="error-message">
                <p>Failed to load products. Please try again.</p>
            </div>
        `;
    } finally {
        // Restore button state
        if (button) {
            button.disabled = false;
            button.innerHTML = '<i class="fas fa-dice"></i> <span>Show Random Products</span>';
        }
    }
}

// Display random products
function displayRandomProducts(products) {
    if (!products || products.length === 0) {
        randomProducts.innerHTML = `
            <div class="no-products-message">
                <p>No products available at the moment.</p>
            </div>
        `;
        return;
    }

    randomProducts.innerHTML = '';
    products.forEach(product => {
        const productCard = createRandomProductCard(product);
        randomProducts.appendChild(productCard);
    });
}

// Create random product card element
function createRandomProductCard(product) {
    const card = document.createElement('div');
    card.className = 'random-product-card';

    // Product header
    const header = document.createElement('div');
    header.className = 'random-product-header';

    const title = document.createElement('h3');
    title.className = 'random-product-title';
    title.textContent = product.title || product.name || 'Product';

    const brand = document.createElement('div');
    brand.className = 'random-product-brand';
    brand.textContent = product.brand || 'Unknown Brand';

    header.appendChild(title);
    header.appendChild(brand);
    card.appendChild(header);

    // Product details
    const details = document.createElement('div');
    details.className = 'random-product-details';

    // Meta info (category, subcategory)
    const metaInfo = document.createElement('div');
    metaInfo.className = 'product-meta-info';

    if (product.category) {
        const categoryBadge = document.createElement('span');
        categoryBadge.className = 'meta-badge';
        categoryBadge.textContent = product.category;
        metaInfo.appendChild(categoryBadge);
    }

    if (product.subcategory) {
        const subcategoryBadge = document.createElement('span');
        subcategoryBadge.className = 'meta-badge';
        subcategoryBadge.textContent = product.subcategory;
        metaInfo.appendChild(subcategoryBadge);
    }

    details.appendChild(metaInfo);

    // Price
    const price = document.createElement('div');
    price.className = 'random-product-price';
    price.textContent = formatPrice(product.price);
    details.appendChild(price);

    // Rating if available
    if (product.rating) {
        const rating = document.createElement('div');
        rating.className = 'rating-display';

        const stars = document.createElement('span');
        stars.className = 'stars';
        stars.textContent = '★'.repeat(Math.round(product.rating)) + '☆'.repeat(5 - Math.round(product.rating));

        const ratingCount = document.createElement('span');
        ratingCount.className = 'rating-count';
        ratingCount.textContent = `(${product.rating_count || 0})`;

        rating.appendChild(stars);
        if (product.rating_count) {
            rating.appendChild(ratingCount);
        }
        details.appendChild(rating);
    }

    // Features
    if (product.features && product.features.length > 0) {
        const features = document.createElement('div');
        features.className = 'random-product-features';

        const topFeatures = product.features.slice(0, 3); // Show max 3 features
        topFeatures.forEach(feature => {
            const featureItem = document.createElement('div');
            featureItem.className = 'feature-item';
            featureItem.innerHTML = `
                <span class="feature-bullet">•</span>
                <span>${feature}</span>
            `;
            features.appendChild(featureItem);
        });

        details.appendChild(features);
    }

    card.appendChild(details);

    // Action buttons
    const actions = document.createElement('div');
    actions.className = 'product-actions';

    const viewDetailsButton = document.createElement('button');
    viewDetailsButton.className = 'btn-view-details';
    viewDetailsButton.textContent = 'View Details';
    viewDetailsButton.addEventListener('click', (e) => {
        e.stopPropagation();
        navigateToProductDetails(product);
    });

    actions.appendChild(viewDetailsButton);
    card.appendChild(actions);

    // Add click event for card (excluding buttons)
    card.addEventListener('click', (e) => {
        if (!e.target.classList.contains('btn-view-details')) {
            navigateToProductDetails(product);
        }
    });

    return card;
}

// Navigate to product details page
function navigateToProductDetails(product) {
    console.log('Navigate to product details:', product);
    // Navigate to product details page with product ID
    window.location.href = `/product/${product.id}`;
}

// Handle AI recommendations
async function handleRecommendations() {
    try {
        // Show loading
        showLoading();
        hideError();

        const response = await fetch(RECOMMENDATIONS_ENDPOINT, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (data.success) {
            if (data.recommendations && data.recommendations.length > 0) {
                displayRecommendations(data.recommendations, data.keywords, data.message);
            } else {
                showError('No recommendations available yet. Try browsing some products and completing the survey first!');
            }
        } else {
            if (data.error && data.error.includes('Not logged in')) {
                showError('Please log in to get personalized recommendations.');
                // Optionally redirect to login after a delay
                setTimeout(() => {
                    window.location.href = '/login';
                }, 2000);
            } else {
                showError(data.error || 'Failed to get recommendations. Please try again.');
            }
        }
    } catch (error) {
        console.error('Recommendations error:', error);
        showError('Network error. Please check your connection and try again.');
    } finally {
        hideLoading();
    }
}

// Display recommendations
function displayRecommendations(recommendations, keywords, message) {
    // Update results title
    resultsTitle.textContent = 'AI Recommendations For You';

    // Show search strategy with keywords
    searchStrategy.textContent = `Based on your preferences: ${keywords.join(', ')}`;
    searchMeta.classList.remove('hidden');

    // Clear previous results
    resultsList.innerHTML = '';

    // Add recommendation message
    if (message) {
        const messageElement = document.createElement('div');
        messageElement.className = 'recommendation-message';
        messageElement.innerHTML = `<p><strong>💡 ${message}</strong></p>`;
        resultsList.appendChild(messageElement);
    }

    // Display recommended products
    recommendations.forEach(product => {
        const productCard = createProductCard(product);
        resultsList.appendChild(productCard);
    });

    // Show results
    searchResults.classList.remove('hidden');
    // randomProductsSection.classList.add('hidden'); // Disabled - section doesn't exist
}

// Handle right side recommendations
async function handleRightRecommendations() {
    if (!rightRecommendButton || !recommendationModal || !recommendationModalBody) return;

    try {
        // Show modal with loading
        showRecommendationModal();
        showRecommendationLoading();

        const response = await fetch(RECOMMENDATIONS_ENDPOINT, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (data.success) {
            if (data.recommendations && data.recommendations.length > 0) {
                displayRecommendationsInModal(data.recommendations, data.keywords, data.message);
            } else {
                showRecommendationError('No recommendations available yet. Try browsing some products and completing the survey first!', 'info');
            }
        } else {
            if (data.error && data.error.includes('Not logged in')) {
                showRecommendationError('Please log in to get personalized recommendations.', 'login');
            } else {
                showRecommendationError(data.error || 'Failed to get recommendations. Please try again.', 'error');
            }
        }
    } catch (error) {
        console.error('Right recommendations error:', error);
        showRecommendationError('Network error. Please check your connection and try again.', 'error');
    }
}

// Show recommendation modal
function showRecommendationModal() {
    if (recommendationModal) {
        recommendationModal.style.display = 'block';
        document.body.style.overflow = 'hidden'; // Prevent background scrolling
    }
}

// Close recommendation modal
function closeRecommendationModal() {
    if (recommendationModal) {
        recommendationModal.style.display = 'none';
        document.body.style.overflow = 'auto'; // Restore scrolling
    }
}

// Show loading state in modal
function showRecommendationLoading() {
    if (recommendationModalBody) {
        recommendationModalBody.innerHTML = `
            <div class="recommendation-loading">
                <div class="recommendation-spinner"></div>
                <p>Getting your personalized recommendations...</p>
            </div>
        `;
    }
}

// Display recommendations in modal
function displayRecommendationsInModal(recommendations, keywords, message) {
    if (!recommendationModalBody) return;

    let modalHTML = '';

    // Add message if provided
    if (message) {
        modalHTML += `
            <div class="recommendation-message">
                <h4>🎯 ${message}</h4>
                <p>Based on your interests: ${keywords.join(', ')}</p>
            </div>
        `;
    }

    // Add recommendation products grid
    modalHTML += '<div class="recommendation-grid">';

    recommendations.forEach(product => {
        modalHTML += `
            <div class="recommendation-product-card" onclick="navigateToProduct(${product.id})">
                <!-- Product image removed to prevent 404 errors -->
                <div class="recommendation-product-info">
                    <h4>${product.name}</h4>
                    <p class="recommendation-product-price">$${product.price}</p>
                    <p class="recommendation-product-category">${product.category}</p>
                    ${product.rating ? `<p class="recommendation-product-rating">⭐ ${product.rating}</p>` : ''}
                </div>
            </div>
        `;
    });

    modalHTML += '</div>';

    recommendationModalBody.innerHTML = modalHTML;
}

// Show error message in modal
function showRecommendationError(text, type = 'info') {
    if (!recommendationModalBody) return;

    const iconMap = {
        'info': 'fas fa-info-circle',
        'error': 'fas fa-exclamation-triangle',
        'login': 'fas fa-user-circle'
    };

    const iconClass = iconMap[type] || 'fas fa-info-circle';
    const titleMap = {
        'info': 'No Recommendations Yet',
        'error': 'Oops! Something went wrong',
        'login': 'Login Required'
    };

    const title = titleMap[type] || 'Information';

    recommendationModalBody.innerHTML = `
        <div class="recommendation-error">
            <i class="${iconClass}"></i>
            <h4>${title}</h4>
            <p>${text}</p>
            ${type === 'login' ? '<button onclick="window.location.href=\'/login\'" class="btn btn-primary">Login Now</button>' : ''}
        </div>
    `;
}

// Navigate to product page
function navigateToProduct(productId) {
    window.location.href = `/product/${productId}`;
}

// Close modal when clicking outside
window.onclick = function(event) {
    if (event.target === recommendationModal) {
        closeRecommendationModal();
    }
    if (event.target === randomProductsModal) {
        closeRandomProductsModal();
    }
}

// Close modal with Escape key
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape' && recommendationModal && recommendationModal.style.display === 'block') {
        closeRecommendationModal();
    }
    if (event.key === 'Escape' && randomProductsModal && randomProductsModal.style.display === 'block') {
        closeRandomProductsModal();
    }
});

// Add recommendation message styles
const recommendationStyles = `
    .recommendation-message {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        text-align: center;
        font-weight: 500;
    }

    .sidebar-recommendation-message {
        background: linear-gradient(135deg, #f093fb20 0%, #f5576c20 100%);
        border: 2px solid #f093fb40;
        color: #333;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        text-align: center;
    }

    .sidebar-recommendation-message p {
        margin: 0.25rem 0;
    }

    .sidebar-recommendation-message strong {
        color: #667eea;
    }

    .sidebar-recommendation-message small {
        color: #666;
        font-size: 0.8rem;
    }
`;

// Add styles to head if not already added
if (!document.getElementById('recommendation-styles')) {
    const styleElement = document.createElement('style');
    styleElement.id = 'recommendation-styles';
    styleElement.textContent = recommendationStyles;
    document.head.appendChild(styleElement);
}

// Random Products Modal Functions
function showRandomProductsModal() {
    if (randomProductsModal && randomProductsModalBody) {
        randomProductsModal.style.display = 'block';
        document.body.style.overflow = 'hidden'; // Prevent background scrolling

        // Load random products
        loadRandomProductsForModal();
    }
}

function closeRandomProductsModal() {
    if (randomProductsModal) {
        randomProductsModal.style.display = 'none';
        document.body.style.overflow = 'auto'; // Restore scrolling
    }
}

// Load random products for modal
async function loadRandomProductsForModal() {
    if (!randomProductsModalBody) return;

    try {
        // Show loading state
        showRandomProductsLoading();

        const response = await fetch(`${RANDOM_PRODUCTS_ENDPOINT}?limit=8`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        if (data.success && data.products) {
            displayRandomProductsInModal(data.products);
        } else {
            throw new Error('No products returned');
        }
    } catch (error) {
        console.error('Error loading random products for modal:', error);
        showRandomProductsError('Failed to load products. Please try again.');
    }
}

// Show loading state in modal
function showRandomProductsLoading() {
    if (randomProductsModalBody) {
        randomProductsModalBody.innerHTML = `
            <div class="random-products-loading">
                <div class="random-products-spinner"></div>
                <p>Finding amazing products for you...</p>
            </div>
        `;
    }
}

// Display random products in modal
function displayRandomProductsInModal(products) {
    if (!randomProductsModalBody || !products || products.length === 0) {
        showRandomProductsError('No products available at the moment.');
        return;
    }

    let productsHTML = '<div class="random-products-grid">';

    products.forEach(product => {
        productsHTML += `
            <div class="random-product-card" onclick="navigateToProduct(${product.id})">
                <!-- Product image removed to prevent 404 errors -->
                <div class="random-product-info">
                    <h3>${product.name}</h3>
                    <p class="random-product-price">$${product.price}</p>
                    ${product.description ? `<p class="random-product-description">${product.description}</p>` : ''}
                    <div class="random-product-meta">
                        <span class="random-product-category">${product.category}</span>
                        ${product.rating ? `
                            <span class="random-product-rating">
                                ⭐ ${product.rating}
                            </span>
                        ` : ''}
                    </div>
                </div>
            </div>
        `;
    });

    productsHTML += '</div>';
    randomProductsModalBody.innerHTML = productsHTML;
}

// Show error message in modal
function showRandomProductsError(message) {
    if (randomProductsModalBody) {
        randomProductsModalBody.innerHTML = `
            <div class="random-products-loading">
                <div style="font-size: 3rem; color: #dc3545; margin-bottom: 1rem;">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <h3 style="color: #333; margin-bottom: 1rem;">Oops! Something went wrong</h3>
                <p style="color: #666; font-size: 1.1rem;">${message}</p>
                <button class="btn btn-primary mt-3" onclick="loadRandomProductsForModal()" style="padding: 0.75rem 1.5rem; font-size: 1rem;">
                    <i class="fas fa-retry"></i> Try Again
                </button>
            </div>
        `;
    }
}