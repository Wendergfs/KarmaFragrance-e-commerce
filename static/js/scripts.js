/**
 * LUXE PARFUM - ENHANCED ECOMMERCE JAVASCRIPT
 * Modern, feature-rich JavaScript for premium fragrance ecommerce
 * Author: Luxe Parfum Development Team
 * Version: 2.0.0
 */

'use strict';

// ==========================================================================
// GLOBAL CONFIGURATION
// ==========================================================================

const ParfumStore = {
    // Configuration
    config: {
        apiEndpoint: '/api/v1/',
        animationDuration: 300,
        debounceDelay: 300,
        cartStorageKey: 'luxe_parfum_cart',
        wishlistStorageKey: 'luxe_parfum_wishlist',
        userPreferencesKey: 'luxe_parfum_preferences'
    },

    // State management
    state: {
        cart: [],
        wishlist: [],
        filters: {},
        currentUser: null,
        isLoading: false,
        notifications: []
    },

    // DOM elements cache
    elements: {},

    // Event handlers
    handlers: {},

    // Utility functions
    utils: {},

    // Animation functions
    animations: {},

    // API functions
    api: {}
};

// ==========================================================================
// UTILITY FUNCTIONS
// ==========================================================================

ParfumStore.utils = {
    /**
     * Debounce function to limit API calls
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * Throttle function for scroll events
     */
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    },

    /**
     * Format currency with proper locale
     */
    formatCurrency(amount, currency = 'USD') {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: currency,
            minimumFractionDigits: 2
        }).format(amount);
    },

    /**
     * Format dates for display
     */
    formatDate(date, options = {}) {
        const defaultOptions = {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        };
        return new Intl.DateTimeFormat('en-US', {...defaultOptions, ...options }).format(new Date(date));
    },

    /**
     * Generate unique IDs
     */
    generateId() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    },

    /**
     * Validate email format
     */
    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    },

    /**
     * Deep clone objects
     */
    deepClone(obj) {
        return JSON.parse(JSON.stringify(obj));
    },

    /**
     * Check if element is in viewport
     */
    isInViewport(element, threshold = 0.1) {
        const rect = element.getBoundingClientRect();
        const windowHeight = window.innerHeight || document.documentElement.clientHeight;
        const windowWidth = window.innerWidth || document.documentElement.clientWidth;

        return (
            rect.top >= -rect.height * threshold &&
            rect.left >= -rect.width * threshold &&
            rect.bottom <= windowHeight + rect.height * threshold &&
            rect.right <= windowWidth + rect.width * threshold
        );
    }
};

// ==========================================================================
// ANIMATION FUNCTIONS
// ==========================================================================

ParfumStore.animations = {
    /**
     * Fade in element
     */
    fadeIn(element, duration = 300) {
        element.style.opacity = '0';
        element.style.transform = 'translateY(20px)';
        element.style.transition = `all ${duration}ms ease-out`;

        requestAnimationFrame(() => {
            element.style.opacity = '1';
            element.style.transform = 'translateY(0)';
        });
    },

    /**
     * Fade out element
     */
    fadeOut(element, duration = 300) {
        element.style.transition = `all ${duration}ms ease-out`;
        element.style.opacity = '0';
        element.style.transform = 'translateY(-20px)';

        setTimeout(() => {
            element.style.display = 'none';
        }, duration);
    },

    /**
     * Slide in from right
     */
    slideInRight(element, duration = 300) {
        element.style.transform = 'translateX(100%)';
        element.style.transition = `transform ${duration}ms ease-out`;

        requestAnimationFrame(() => {
            element.style.transform = 'translateX(0)';
        });
    },

    /**
     * Scale animation
     */
    scaleIn(element, duration = 300) {
        element.style.transform = 'scale(0.8)';
        element.style.opacity = '0';
        element.style.transition = `all ${duration}ms cubic-bezier(0.34, 1.56, 0.64, 1)`;

        requestAnimationFrame(() => {
            element.style.transform = 'scale(1)';
            element.style.opacity = '1';
        });
    },

    /**
     * Pulse animation for notifications
     */
    pulse(element, duration = 600) {
        element.style.animation = `pulse ${duration}ms ease-in-out`;
        setTimeout(() => {
            element.style.animation = '';
        }, duration);
    },

    /**
     * Shake animation for errors
     */
    shake(element, duration = 500) {
        element.style.animation = `shake ${duration}ms ease-in-out`;
        setTimeout(() => {
            element.style.animation = '';
        }, duration);
    }
};

// ==========================================================================
// NOTIFICATION SYSTEM
// ==========================================================================

ParfumStore.notifications = {
    container: null,

    init() {
        // Create notification container if it doesn't exist
        if (!this.container) {
            this.container = document.createElement('div');
            this.container.className = 'notification-container';
            this.container.style.cssText = `
                position: fixed;
                top: 100px;
                right: 20px;
                z-index: 10000;
                pointer-events: none;
            `;
            document.body.appendChild(this.container);
        }
    },

    show(message, type = 'info', duration = 4000) {
        this.init();

        const notification = document.createElement('div');
        const id = ParfumStore.utils.generateId();

        notification.className = `notification notification-${type}`;
        notification.setAttribute('data-notification-id', id);
        notification.style.cssText = `
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 12px;
            padding: 16px 20px;
            margin-bottom: 12px;
            box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37);
            transform: translateX(400px);
            transition: all 0.3s ease-out;
            pointer-events: auto;
            cursor: pointer;
            max-width: 350px;
            word-wrap: break-word;
        `;

        // Set colors based on type
        const colors = {
            success: { border: '#28a745', text: '#155724', icon: 'check-circle' },
            error: { border: '#dc3545', text: '#721c24', icon: 'exclamation-triangle' },
            warning: { border: '#ffc107', text: '#856404', icon: 'exclamation-circle' },
            info: { border: '#17a2b8', text: '#0c5460', icon: 'info-circle' }
        };

        const color = colors[type] || colors.info;
        notification.style.borderLeftColor = color.border;
        notification.style.borderLeftWidth = '4px';
        notification.style.color = color.text;

        notification.innerHTML = `
            <div style="display: flex; align-items: center; gap: 12px;">
                <i class="fas fa-${color.icon}" style="color: ${color.border}; font-size: 18px;"></i>
                <span style="flex: 1; font-weight: 500;">${message}</span>
                <i class="fas fa-times" style="opacity: 0.5; cursor: pointer; padding: 4px;" onclick="ParfumStore.notifications.hide('${id}')"></i>
            </div>
        `;

        this.container.appendChild(notification);

        // Animate in
        requestAnimationFrame(() => {
            notification.style.transform = 'translateX(0)';
        });

        // Auto hide
        if (duration > 0) {
            setTimeout(() => {
                this.hide(id);
            }, duration);
        }

        // Click to dismiss
        notification.addEventListener('click', (e) => {
            if (e.target.classList.contains('fa-times')) return;
            this.hide(id);
        });

        return id;
    },

    hide(id) {
        const notification = document.querySelector(`[data-notification-id="${id}"]`);
        if (notification) {
            notification.style.transform = 'translateX(400px)';
            notification.style.opacity = '0';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }
    },

    success(message, duration) {
        return this.show(message, 'success', duration);
    },

    error(message, duration) {
        return this.show(message, 'error', duration);
    },

    warning(message, duration) {
        return this.show(message, 'warning', duration);
    },

    info(message, duration) {
        return this.show(message, 'info', duration);
    }
};

// ==========================================================================
// SHOPPING CART FUNCTIONALITY
// ==========================================================================

ParfumStore.cart = {
    init() {
        this.loadFromStorage();
        this.updateCartBadge();
        this.bindEvents();
    },

    loadFromStorage() {
        try {
            const stored = localStorage.getItem(ParfumStore.config.cartStorageKey);
            ParfumStore.state.cart = stored ? JSON.parse(stored) : [];
        } catch (e) {
            console.error('Error loading cart from storage:', e);
            ParfumStore.state.cart = [];
        }
    },

    saveToStorage() {
        try {
            localStorage.setItem(ParfumStore.config.cartStorageKey, JSON.stringify(ParfumStore.state.cart));
        } catch (e) {
            console.error('Error saving cart to storage:', e);
        }
    },

    addItem(product, quantity = 1) {
        const existingItem = ParfumStore.state.cart.find(item => item.id === product.id);

        if (existingItem) {
            existingItem.quantity += quantity;
            ParfumStore.notifications.info(`Updated ${product.name} quantity to ${existingItem.quantity}`);
        } else {
            ParfumStore.state.cart.push({
                id: product.id,
                name: product.name,
                price: product.price,
                image: product.image,
                quantity: quantity
            });
            ParfumStore.notifications.success(`Added ${product.name} to cart!`);
        }

        this.saveToStorage();
        this.updateCartBadge();
        this.animateCartButton();

        // Track event
        this.trackEvent('add_to_cart', product);
    },

    removeItem(productId) {
        const index = ParfumStore.state.cart.findIndex(item => item.id === productId);
        if (index > -1) {
            const removedItem = ParfumStore.state.cart.splice(index, 1)[0];
            ParfumStore.notifications.info(`Removed ${removedItem.name} from cart`);

            this.saveToStorage();
            this.updateCartBadge();

            // Track event
            this.trackEvent('remove_from_cart', removedItem);
        }
    },

    updateQuantity(productId, quantity) {
        const item = ParfumStore.state.cart.find(item => item.id === productId);
        if (item) {
            if (quantity <= 0) {
                this.removeItem(productId);
            } else {
                item.quantity = quantity;
                this.saveToStorage();
                this.updateCartBadge();
            }
        }
    },

    getTotal() {
        return ParfumStore.state.cart.reduce((total, item) => {
            return total + (item.price * item.quantity);
        }, 0);
    },

    getItemCount() {
        return ParfumStore.state.cart.reduce((count, item) => {
            return count + item.quantity;
        }, 0);
    },

    updateCartBadge() {
        const badge = document.querySelector('.cart-badge, #cartBadge');
        const count = this.getItemCount();

        if (badge) {
            badge.textContent = count;
            badge.style.display = count > 0 ? 'flex' : 'none';

            if (count > 0) {
                ParfumStore.animations.pulse(badge);
            }
        }
    },

    animateCartButton() {
        const cartButton = document.querySelector('[href*="cart"], .cart-link');
        if (cartButton) {
            ParfumStore.animations.pulse(cartButton);
        }
    },

    bindEvents() {
        // Add to cart buttons
        document.addEventListener('click', (e) => {
            if (e.target.matches('.btn-add-to-cart, [data-action="add-to-cart"]')) {
                e.preventDefault();

                const productCard = e.target.closest('.product-card');
                if (productCard) {
                    const product = this.extractProductData(productCard);
                    this.addItem(product);
                }
            }
        });
    },

    extractProductData(productCard) {
        return {
            id: productCard.dataset.productId || ParfumStore.utils.generateId(),
            name: productCard.querySelector('.product-card-title').textContent || 'Unknown Product',
            price: parseFloat(productCard.querySelector('.product-card-price').dataset.price || '0'),
            image: productCard.querySelector('.product-card-image img').src || ''
        };
    },

    trackEvent(event, product) {
        // Google Analytics or other tracking
        if (typeof gtag !== 'undefined') {
            gtag('event', event, {
                currency: 'USD',
                value: product.price,
                items: [{
                    item_id: product.id,
                    item_name: product.name,
                    price: product.price,
                    quantity: 1
                }]
            });
        }
    }
};

// ==========================================================================
// WISHLIST FUNCTIONALITY
// ==========================================================================

ParfumStore.wishlist = {
    init() {
        this.loadFromStorage();
        this.bindEvents();
    },

    loadFromStorage() {
        try {
            const stored = localStorage.getItem(ParfumStore.config.wishlistStorageKey);
            ParfumStore.state.wishlist = stored ? JSON.parse(stored) : [];
        } catch (e) {
            console.error('Error loading wishlist from storage:', e);
            ParfumStore.state.wishlist = [];
        }
    },

    saveToStorage() {
        try {
            localStorage.setItem(ParfumStore.config.wishlistStorageKey, JSON.stringify(ParfumStore.state.wishlist));
        } catch (e) {
            console.error('Error saving wishlist to storage:', e);
        }
    },

    toggle(product) {
        const index = ParfumStore.state.wishlist.findIndex(item => item.id === product.id);

        if (index > -1) {
            ParfumStore.state.wishlist.splice(index, 1);
            ParfumStore.notifications.info(`Removed ${product.name} from wishlist`);
        } else {
            ParfumStore.state.wishlist.push(product);
            ParfumStore.notifications.success(`Added ${product.name} to wishlist!`);
        }

        this.saveToStorage();
        this.updateWishlistButtons();
    },

    isInWishlist(productId) {
        return ParfumStore.state.wishlist.some(item => item.id === productId);
    },

    updateWishlistButtons() {
        document.querySelectorAll('[data-action="toggle-wishlist"]').forEach(button => {
            const productId = button.dataset.productId;
            const isInWishlist = this.isInWishlist(productId);

            button.classList.toggle('active', isInWishlist);
            button.querySelector('i').className = isInWishlist ? 'fas fa-heart' : 'far fa-heart';
        });
    },

    bindEvents() {
        document.addEventListener('click', (e) => {
            if (e.target.matches('[data-action="toggle-wishlist"], [data-action="toggle-wishlist"] *')) {
                e.preventDefault();

                const button = e.target.closest('[data-action="toggle-wishlist"]');
                const productCard = button.closest('.product-card');

                if (productCard) {
                    const product = ParfumStore.cart.extractProductData(productCard);
                    this.toggle(product);
                }
            }
        });
    }
};

// ==========================================================================
// SEARCH AND FILTERING
// ==========================================================================

ParfumStore.search = {
    init() {
        this.bindEvents();
        this.setupFilters();
    },

    bindEvents() {
        // Search input
        const searchInput = document.querySelector('#searchInput, .search-input');
        if (searchInput) {
            const debouncedSearch = ParfumStore.utils.debounce(this.performSearch.bind(this), 300);
            searchInput.addEventListener('input', debouncedSearch);
        }

        // Filter buttons
        document.addEventListener('click', (e) => {
            if (e.target.matches('.filter-btn, [data-filter]')) {
                e.preventDefault();
                const filterType = e.target.dataset.filter;
                const filterValue = e.target.dataset.value;
                this.toggleFilter(filterType, filterValue);
            }
        });

        // Sort dropdown
        const sortSelect = document.querySelector('#sortSelect, .sort-select');
        if (sortSelect) {
            sortSelect.addEventListener('change', (e) => {
                this.sortProducts(e.target.value);
            });
        }
    },

    performSearch(query) {
        const products = document.querySelectorAll('.product-card');
        const searchTerm = query.target.value.toLowerCase().trim();

        products.forEach(product => {
            const title = product.querySelector('.product-card-title').textContent.toLowerCase() || '';
            const description = product.querySelector('.product-card-description').textContent.toLowerCase() || '';
            const isVisible = title.includes(searchTerm) || description.includes(searchTerm);

            if (isVisible) {
                product.style.display = '';
                ParfumStore.animations.fadeIn(product);
            } else {
                product.style.display = 'none';
            }
        });

        this.updateResultsCount();
    },

    toggleFilter(type, value) {
        if (!ParfumStore.state.filters[type]) {
            ParfumStore.state.filters[type] = [];
        }

        const index = ParfumStore.state.filters[type].indexOf(value);
        if (index > -1) {
            ParfumStore.state.filters[type].splice(index, 1);
        } else {
            ParfumStore.state.filters[type].push(value);
        }

        this.applyFilters();
        this.updateFilterButtons();
    },

    applyFilters() {
        const products = document.querySelectorAll('.product-card');

        products.forEach(product => {
            let isVisible = true;

            // Apply each filter type
            Object.entries(ParfumStore.state.filters).forEach(([type, values]) => {
                if (values.length > 0) {
                    const productValue = product.dataset[type];
                    if (!productValue || !values.includes(productValue)) {
                        isVisible = false;
                    }
                }
            });

            if (isVisible) {
                product.style.display = '';
                ParfumStore.animations.fadeIn(product, 200);
            } else {
                product.style.display = 'none';
            }
        });

        this.updateResultsCount();
    },

    sortProducts(sortBy) {
        const container = document.querySelector('.product-list');
        const products = Array.from(container.querySelectorAll('.product-card'));

        products.sort((a, b) => {
            switch (sortBy) {
                case 'price-low':
                    return parseFloat(a.dataset.price || 0) - parseFloat(b.dataset.price || 0);
                case 'price-high':
                    return parseFloat(b.dataset.price || 0) - parseFloat(a.dataset.price || 0);
                case 'name':
                    return a.querySelector('.product-card-title').textContent.localeCompare(
                        b.querySelector('.product-card-title').textContent
                    );
                case 'newest':
                    return new Date(b.dataset.created || 0) - new Date(a.dataset.created || 0);
                default:
                    return 0;
            }
        });

        // Re-append sorted products
        products.forEach(product => {
            container.appendChild(product);
            ParfumStore.animations.fadeIn(product, 100);
        });
    },

    updateResultsCount() {
        const visibleProducts = document.querySelectorAll('.product-card:not([style*="display: none"])');
        const countElement = document.querySelector('.results-count');

        if (countElement) {
            countElement.textContent = `${visibleProducts.length} product${visibleProducts.length !== 1 ? 's' : ''} found`;
        }
    },

    updateFilterButtons() {
        document.querySelectorAll('[data-filter]').forEach(button => {
            const filterType = button.dataset.filter;
            const filterValue = button.dataset.value;
            const isActive = ParfumStore.state.filters[filterType].includes(filterValue);

            button.classList.toggle('active', isActive);
        });
    },

    setupFilters() {
        // Initialize filter UI if needed
        this.updateResultsCount();
    }
};

// ==========================================================================
// SCROLL ANIMATIONS & LAZY LOADING
// ==========================================================================

ParfumStore.scrollAnimations = {
    init() {
        this.setupIntersectionObserver();
        this.bindScrollEvents();
    },

    setupIntersectionObserver() {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        this.observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');

                    // Lazy load images
                    const images = entry.target.querySelectorAll('img[data-src]');
                    images.forEach(img => {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    });

                    this.observer.unobserve(entry.target);
                }
            });
        }, observerOptions);

        // Observe all elements with fade-in class
        document.querySelectorAll('.fade-in, .product-card').forEach(el => {
            this.observer.observe(el);
        });
    },

    bindScrollEvents() {
        const throttledScroll = ParfumStore.utils.throttle(this.onScroll.bind(this), 16);
        window.addEventListener('scroll', throttledScroll);
    },

    onScroll() {
        // Navbar hide/show on scroll
        const navbar = document.querySelector('.navbar-custom, header');
        if (navbar) {
            const currentScroll = window.pageYOffset;

            if (currentScroll > this.lastScroll && currentScroll > 100) {
                navbar.style.transform = 'translateY(-100%)';
            } else {
                navbar.style.transform = 'translateY(0)';
            }

            this.lastScroll = currentScroll;
        }

        // Parallax effects
        const parallaxElements = document.querySelectorAll('[data-parallax]');
        parallaxElements.forEach(element => {
            const speed = parseFloat(element.dataset.parallax) || 0.5;
            const yPos = -(window.pageYOffset * speed);
            element.style.transform = `translateY(${yPos}px)`;
        });
    },

    lastScroll: 0
};

// ==========================================================================
// PERFORMANCE MONITORING
// ==========================================================================

ParfumStore.performance = {
    init() {
        this.trackPageLoad();
        this.monitorErrors();
    },

    trackPageLoad() {
        window.addEventListener('load', () => {
            // Track performance metrics
            if (performance.mark && performance.measure) {
                performance.mark('app-ready');

                const navigation = performance.getEntriesByType('navigation')[0];
                if (navigation) {
                    console.log('Page Load Performance:', {
                        domContentLoaded: navigation.domContentLoadedEventEnd - navigation.fetchStart,
                        loadComplete: navigation.loadEventEnd - navigation.fetchStart,
                        firstPaint: performance.getEntriesByName('first-paint')[0].startTime || 0
                    });
                }
            }
        });
    },

    monitorErrors() {
        window.addEventListener('error', (e) => {
            console.error('JavaScript Error:', {
                message: e.message,
                filename: e.filename,
                line: e.lineno,
                column: e.colno,
                stack: e.error.stack
            });
        });

        window.addEventListener('unhandledrejection', (e) => {
            console.error('Unhandled Promise Rejection:', e.reason);
        });
    }
};

// ==========================================================================
// MAIN INITIALIZATION
// ==========================================================================

ParfumStore.init = function() {
    console.log('🌸 Luxe Parfum Store - Enhanced Experience Loading...');

    // Initialize all modules
    try {
        this.notifications.init();
        this.cart.init();
        this.wishlist.init();
        this.search.init();
        this.scrollAnimations.init();
        this.performance.init();

        // Add CSS animations
        this.addDynamicStyles();

        // Initialize page-specific functionality
        this.initPageSpecific();

        console.log('✨ Luxe Parfum Store - Fully Loaded & Ready!');

        // Show welcome notification for first-time visitors
        if (!localStorage.getItem('luxe_parfum_visited')) {
            setTimeout(() => {
                this.notifications.success('Welcome to Luxe Parfum! Discover your perfect fragrance.', 5000);
                localStorage.setItem('luxe_parfum_visited', 'true');
            }, 1000);
        }

    } catch (error) {
        console.error('Error initializing Parfum Store:', error);
        this.notifications.error('Some features may not work properly. Please refresh the page.');
    }
};

ParfumStore.addDynamicStyles = function() {
    const style = document.createElement('style');
    style.textContent = `
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        
        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            10%, 30%, 50%, 70%, 90% { transform: translateX(-4px); }
            20%, 40%, 60%, 80% { transform: translateX(4px); }
        }
        
        .notification-container {
            pointer-events: none;
        }
        
        .notification {
            pointer-events: auto;
        }
        
        .filter-btn.active {
            background: linear-gradient(45deg, var(--primary-gold), var(--primary-gold-light)) !important;
            color: var(--primary-dark) !important;
        }
    `;
    document.head.appendChild(style);
};

ParfumStore.initPageSpecific = function() {
    const path = window.location.pathname;

    // Product listing page
    if (path.includes('products') || document.querySelector('.product-list')) {
        this.initProductListing();
    }

    // Product detail page
    if (path.includes('product/') || document.querySelector('.product-detail')) {
        this.initProductDetail();
    }

    // Cart page
    if (path.includes('cart') || document.querySelector('.cart-detail')) {
        this.initCartPage();
    }
};

ParfumStore.initProductListing = function() {
    // Add enhanced product card interactions
    document.querySelectorAll('.product-card').forEach(card => {
        card.addEventListener('mouseenter', () => {
            ParfumStore.animations.scaleIn(card.querySelector('.product-card-image'), 200);
        });
    });
};

ParfumStore.initProductDetail = function() {
    // Add product image gallery, reviews, etc.
    console.log('Product detail page initialized');
};

ParfumStore.initCartPage = function() {
    // Add cart-specific functionality
    console.log('Cart page initialized');
};

// ==========================================================================
// AUTO-INITIALIZATION
// ==========================================================================

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => ParfumStore.init());
} else {
    ParfumStore.init();
}

// Export for global access
window.ParfumStore = ParfumStore;