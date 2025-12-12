// UI Handler - Sidebar, mobile UI, theme switcher, dan utility functions
class UIHandler {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        this.initializeTheme();
        this.initializeMobileUI();
        this.initializeWelcomeState();
        this.bindUtilityEvents();
    }

    bindEvents() {
        // Sidebar toggle functionality
        window.toggleSidebar = () => this.toggleSidebar();
        
        // Create new conversation
        window.createConversation = () => this.startNewConversation();
        
        // Window resize handler
        window.addEventListener('resize', () => this.showMobileUI());
        document.addEventListener('DOMContentLoaded', () => this.showMobileUI());

        // Swipe gestures
        this.initializeSwipeGestures();
        
        // Click outside to close sidebar
        this.initializeClickOutside();
    }

    initializeTheme() {
        document.addEventListener('DOMContentLoaded', () => {
            // Enhanced Theme Switcher Logic with System Detection
            const setTheme = (theme) => {
                console.log(`🎨 setTheme called with: ${theme}`);
                
                // Set theme attribute
                document.documentElement.setAttribute('data-theme', theme);
                localStorage.setItem('theme', theme);
                
                console.log(`📝 Theme attribute set to: ${document.documentElement.getAttribute('data-theme')}`);
                console.log(`💾 Theme saved to localStorage: ${localStorage.getItem('theme')}`);
                
                // Update button active state
                const lightBtn = document.getElementById('themeLightBtn');
                const darkBtn = document.getElementById('themeDarkBtn');
                
                console.log('🔍 Buttons for state update:', { 
                    lightBtn: !!lightBtn, 
                    darkBtn: !!darkBtn 
                });
                
                if (lightBtn && darkBtn) {
                    // Remove active class from both
                    lightBtn.classList.remove('active');
                    darkBtn.classList.remove('active');
                    
                    // Add active class to selected theme
                    if (theme === 'light') {
                        lightBtn.classList.add('active');
                        console.log('✅ Light button set to active');
                    } else {
                        darkBtn.classList.add('active');
                        console.log('✅ Dark button set to active');
                    }
                    
                    console.log('🎯 Button classes after update:', {
                        lightActive: lightBtn.classList.contains('active'),
                        darkActive: darkBtn.classList.contains('active')
                    });
                }
                
                // Update meta theme-color for mobile browsers
                const uiHandler = window.uiHandler || this;
                if (uiHandler && uiHandler.updateMetaThemeColor) {
                    uiHandler.updateMetaThemeColor(theme);
                }
                
                // Check if CSS variables are working
                const computedBg = getComputedStyle(document.documentElement).getPropertyValue('--bg-primary');
                console.log(`🎨 CSS Variable --bg-primary: ${computedBg}`);
                
                console.log(`✅ Theme successfully switched to: ${theme}`);
            };

            // Detect system theme preference
            const getSystemTheme = () => {
                if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
                    return 'dark';
                }
                return 'light';
            };

            // Event listeners with detailed logging
            const lightBtn = document.getElementById('themeLightBtn');
            const darkBtn = document.getElementById('themeDarkBtn');
            
            console.log('🔍 Theme buttons found:', { 
                lightBtn: !!lightBtn, 
                darkBtn: !!darkBtn,
                lightBtnElement: lightBtn,
                darkBtnElement: darkBtn
            });
            
            if (lightBtn) {
                console.log('✅ Setting up light button click handler');
                lightBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    console.log('🌞 LIGHT BUTTON CLICKED!');
                    console.log('📊 Before theme change:', {
                        currentTheme: document.documentElement.getAttribute('data-theme'),
                        storedTheme: localStorage.getItem('theme')
                    });
                    setTheme('light');
                    console.log('📊 After theme change:', {
                        currentTheme: document.documentElement.getAttribute('data-theme'),
                        storedTheme: localStorage.getItem('theme')
                    });
                    this.showThemeToast('Light mode activated ☀️');
                });
            } else {
                console.error('❌ Light button not found!');
            }
            
            if (darkBtn) {
                console.log('✅ Setting up dark button click handler');
                darkBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    console.log('🌙 DARK BUTTON CLICKED!');
                    console.log('📊 Before theme change:', {
                        currentTheme: document.documentElement.getAttribute('data-theme'),
                        storedTheme: localStorage.getItem('theme')
                    });
                    setTheme('dark');
                    console.log('📊 After theme change:', {
                        currentTheme: document.documentElement.getAttribute('data-theme'),
                        storedTheme: localStorage.getItem('theme')
                    });
                    this.showThemeToast('Dark mode activated 🌙');
                });
            } else {
                console.error('❌ Dark button not found!');
            }

            // Initialize theme on load
            const savedTheme = localStorage.getItem('theme');
            const systemTheme = getSystemTheme();
            const initialTheme = savedTheme || systemTheme;
            
            console.log(`🚀 Initializing theme: ${initialTheme}`);
            
            // Force set theme immediately
            document.documentElement.setAttribute('data-theme', initialTheme);
            
            setTheme(initialTheme);
            
            // Listen for system theme changes
            if (window.matchMedia) {
                window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
                    // Only auto-switch if user hasn't manually set a preference
                    if (!localStorage.getItem('theme')) {
                        const newTheme = e.matches ? 'dark' : 'light';
                        setTheme(newTheme);
                        const uiHandler = window.uiHandler || this;
                        if (uiHandler && uiHandler.showThemeToast) {
                            uiHandler.showThemeToast(`Auto-switched to ${newTheme} mode`);
                        }
                    }
                });
            }
        });
    }

    updateMetaThemeColor(theme) {
        let metaThemeColor = document.querySelector('meta[name="theme-color"]');
        if (!metaThemeColor) {
            metaThemeColor = document.createElement('meta');
            metaThemeColor.name = 'theme-color';
            document.head.appendChild(metaThemeColor);
        }
        
        const color = theme === 'dark' ? '#1f2937' : '#ffffff';
        metaThemeColor.content = color;
    }

    showThemeToast(message) {
        // Create toast notification for theme changes
        const toast = document.createElement('div');
        toast.className = 'theme-toast';
        toast.textContent = message;
        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: var(--bg-secondary);
            color: var(--text-primary);
            padding: 8px 16px;
            border-radius: 8px;
            border: 1px solid var(--border-primary);
            font-size: 14px;
            z-index: 10000;
            opacity: 0;
            transform: translateY(-10px);
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px var(--shadow-md);
        `;
        
        document.body.appendChild(toast);
        
        // Animate in
        setTimeout(() => {
            toast.style.opacity = '1';
            toast.style.transform = 'translateY(0)';
        }, 10);
        
        // Remove after 2 seconds
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 2000);
    }

    toggleSidebar() {
        const sidebar = document.querySelector('.sidebar');
        const toggleBtn = document.querySelector('.sidebar-toggle');
        const icon = toggleBtn ? toggleBtn.querySelector('i') : null;
        const overlay = document.getElementById('mobileOverlay');
        let isMobile = window.innerWidth <= 576;
        
        if (isMobile) {
            // Mobile behavior - show/hide sidebar
            if (sidebar.classList.contains('show')) {
                sidebar.classList.remove('show');
                toggleBtn.title = 'Buka sidebar';
                if (icon) { 
                    icon.classList.remove('fa-chevron-left'); 
                    icon.classList.add('fa-chevron-right'); 
                }
                if (overlay) overlay.style.display = 'none';
            } else {
                sidebar.classList.add('show');
                toggleBtn.title = 'Tutup sidebar';
                if (icon) { 
                    icon.classList.remove('fa-chevron-right'); 
                    icon.classList.add('fa-chevron-left'); 
                }
                if (overlay) overlay.style.display = 'block';
            }
        } else {
            // Desktop behavior - collapse/expand sidebar
            if (sidebar.classList.contains('collapsed')) {
                sidebar.classList.remove('collapsed');
                toggleBtn.title = 'Tutup sidebar';
                if (icon) { 
                    icon.classList.remove('fa-chevron-right'); 
                    icon.classList.add('fa-chevron-left'); 
                }
            } else {
                sidebar.classList.add('collapsed');
                toggleBtn.title = 'Buka sidebar';
                if (icon) { 
                    icon.classList.remove('fa-chevron-left'); 
                    icon.classList.add('fa-chevron-right'); 
                }
            }
        }
    }

    initializeMobileUI() {
        // Mobile overlay close handler
        window.closeSidebarOnOverlay = () => {
            const sidebar = document.querySelector('.sidebar');
            sidebar.classList.remove('show');
            document.getElementById('mobileOverlay').style.display = 'none';
        };
    }

    showMobileUI() {
        const btn = document.getElementById('mobileMenuBtn');
        const overlay = document.getElementById('mobileOverlay');
        try {
            if (window.innerWidth <= 768) {
                if (btn) btn.style.display = 'flex';
            } else {
                if (btn) btn.style.display = 'none';
                if (overlay) overlay.style.display = 'none';
            }
        } catch (e) {
            // defensive: some browsers may throw when style is inaccessible
            console.warn('showMobileUI defensive catch', e);
        }
    }

    initializeSwipeGestures() {
        let touchStartX = null;
        let touchStartY = null;
        const threshold = 50; // minimum px to consider as swipe

        document.addEventListener('touchstart', (e) => {
            if (!e.touches || e.touches.length > 1) return;
            touchStartX = e.touches[0].clientX;
            touchStartY = e.touches[0].clientY;
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (touchStartX === null) return;
            const touchEndX = e.changedTouches[0].clientX;
            const touchEndY = e.changedTouches[0].clientY;
            const dx = touchEndX - touchStartX;
            const dy = Math.abs(touchEndY - touchStartY);

            // Ignore vertical swipes
            if (dy > 100) { 
                touchStartX = null; 
                touchStartY = null; 
                return; 
            }

            // If swipe from right to left -> open sidebar if near right edge
            if (dx < -threshold && window.innerWidth <= 768) {
                const sidebar = document.querySelector('.sidebar');
                sidebar.classList.add('show');
                document.getElementById('mobileOverlay').style.display = 'block';
            }

            // If swipe from left to right -> close sidebar
            if (dx > threshold && window.innerWidth <= 768) {
                const sidebar = document.querySelector('.sidebar');
                sidebar.classList.remove('show');
                document.getElementById('mobileOverlay').style.display = 'none';
            }

            touchStartX = null;
            touchStartY = null;
        }, { passive: true });
    }

    initializeClickOutside() {
        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (event) => {
            const sidebar = document.querySelector('.sidebar');
            const toggleBtn = document.querySelector('.sidebar-toggle');
            let isMobile = window.innerWidth <= 576;
            
            if (!isMobile) return;
            if (!sidebar.classList.contains('show')) return;
            
            const clickedInsideSidebar = sidebar.contains(event.target);
            const clickedToggle = toggleBtn && toggleBtn.contains(event.target);
            
            if (!clickedInsideSidebar && !clickedToggle) {
                sidebar.classList.remove('show');
                toggleBtn.title = 'Buka sidebar';
                document.getElementById('mobileOverlay').style.display = 'none';
            }
        });
    }

    startNewConversation() {
        const chatMessages = document.getElementById('chatMessages');
        
        // Clear all messages
        chatMessages.innerHTML = '';
        
        // Add welcome message back
        const welcomeDiv = document.createElement('div');
        welcomeDiv.className = 'welcome-message';
        welcomeDiv.textContent = 'Ada yang bisa saya bantu?';
        chatMessages.appendChild(welcomeDiv);
        
        // Add welcome input container back
        const welcomeInputContainer = document.createElement('div');
        welcomeInputContainer.className = 'welcome-input-container';
        welcomeInputContainer.innerHTML = `
            <div class="input-group">
                <textarea class="message-input" id="messageInput" 
                          placeholder="Tanya seputar BMKG disini....." 
                          autocomplete="off"
                          rows="1"
                          wrap="soft"
                          oninput="autoResize(this)"
                          onkeypress="handleKeyPress(event)"></textarea>
                <button class="send-btn" id="sendBtnWelcome" onclick="sendMessage()">
                    <i class="fas fa-paper-plane"></i>
                </button>
            </div>
        `;
        chatMessages.appendChild(welcomeInputContainer);
        
        // Hide chat input container
        const chatInputContainer = document.getElementById('chatInputContainer');
        if (chatInputContainer) {
            chatInputContainer.style.display = 'none';
        }
        
        // Reset chat messages styling to welcome state
        chatMessages.classList.add('center-welcome');
        
        // Focus on welcome input
        setTimeout(() => {
            const welcomeInput = document.getElementById('messageInput');
            if (welcomeInput) {
                welcomeInput.focus();
                // Re-enhance the new input
                if (window.enhancedInputHandler) {
                    window.enhancedInputHandler.enhanceInput(welcomeInput);
                }
            }
        }, 100);
    }

    initializeWelcomeState() {
        // Center welcome area vertically on load (if welcome-message present)
        document.addEventListener('DOMContentLoaded', () => {
            try {
                const chatMessages = document.getElementById('chatMessages');
                if (chatMessages && chatMessages.querySelector('.welcome-message')) {
                    chatMessages.classList.add('center-welcome');
                }
            } catch (e) { /* ignore */ }
        });
    }

    bindUtilityEvents() {
        // Hide any suggestion/autocomplete elements that might appear
        const hideSuggestions = () => {
            const suggestions = document.querySelectorAll('[data-suggestion], [data-autocomplete], [data-history], .suggestion, .autocomplete, .history-entry, .entry-suggestion, .tooltip, .popup, [title], [data-tooltip], [data-popup]');
            suggestions.forEach(el => {
                el.style.display = 'none';
            });
        };

        // Run on page load and periodically
        document.addEventListener('DOMContentLoaded', hideSuggestions);
        setInterval(hideSuggestions, 1000);

        // Robust anchor click handler: ensure links inside chat open even if other layers intercept
        document.addEventListener('click', (e) => {
            try {
                const a = e.target.closest && e.target.closest('a');
                if (!a) return;
                // only handle links inside message bubbles
                if (a.closest && a.closest('.message-content')) {
                    e.preventDefault();
                    // open in new tab/window; fallback to navigating
                    try { 
                        window.open(a.href, '_blank'); 
                    } catch (err) { 
                        window.location.href = a.href; 
                    }
                }
            } catch (_) { /* ignore */ }
        });
    }

    // Utility functions
    escapeHtml(str) {
        return String(str)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    formatByWidth(rawHtml) {
        // Simple formatting - just return the HTML as is
        // No need for complex wrapping that creates unnecessary divs
        return rawHtml;
    }
}

// Initialize UI Handler
window.uiHandler = new UIHandler();

// Global functions for backward compatibility (these are needed by HTML onclick handlers)
window.handleKeyPress = (event) => {
    if (window.chatHandler) {
        window.chatHandler.handleKeyPress(event);
    }
};

// Legacy function for backward compatibility
window.requestLocation = () => {
    if (window.locationHandler) {
        window.locationHandler.refreshLocation();
    }
};

// Debug functions for testing theme switching
window.debugTheme = () => {
    console.log('🔍 Theme Debug Info:');
    console.log('Current theme:', document.documentElement.getAttribute('data-theme'));
    console.log('Stored theme:', localStorage.getItem('theme'));
    
    const lightBtn = document.getElementById('themeLightBtn');
    const darkBtn = document.getElementById('themeDarkBtn');
    
    console.log('Buttons:', {
        lightBtn: !!lightBtn,
        darkBtn: !!darkBtn,
        lightActive: lightBtn?.classList.contains('active'),
        darkActive: darkBtn?.classList.contains('active')
    });
    
    console.log('CSS Variables:', {
        bgPrimary: getComputedStyle(document.documentElement).getPropertyValue('--bg-primary'),
        textPrimary: getComputedStyle(document.documentElement).getPropertyValue('--text-primary')
    });
    
    console.log('Body styles:', {
        backgroundColor: getComputedStyle(document.body).backgroundColor,
        color: getComputedStyle(document.body).color
    });
};

window.testDarkMode = () => {
    console.log('🧪 Testing dark mode manually...');
    document.documentElement.setAttribute('data-theme', 'dark');
    localStorage.setItem('theme', 'dark');
    console.log('✅ Dark mode set manually');
    window.debugTheme();
};

window.testLightMode = () => {
    console.log('🧪 Testing light mode manually...');
    document.documentElement.setAttribute('data-theme', 'light');
    localStorage.setItem('theme', 'light');
    console.log('✅ Light mode set manually');
    window.debugTheme();
};

window.clickDarkButton = () => {
    console.log('🖱️ Simulating dark button click...');
    const darkBtn = document.getElementById('themeDarkBtn');
    if (darkBtn) {
        darkBtn.click();
        console.log('✅ Dark button clicked programmatically');
    } else {
        console.error('❌ Dark button not found!');
    }
};

window.clickLightButton = () => {
    console.log('🖱️ Simulating light button click...');
    const lightBtn = document.getElementById('themeLightBtn');
    if (lightBtn) {
        lightBtn.click();
        console.log('✅ Light button clicked programmatically');
    } else {
        console.error('❌ Light button not found!');
    }
};

window.testThemeToggle = () => {
    console.log('🧪 Testing theme toggle...');
    const currentTheme = document.documentElement.getAttribute('data-theme');
    console.log('Current theme:', currentTheme);
    
    if (currentTheme === 'dark') {
        console.log('🌞 Switching to light...');
        window.clickLightButton();
    } else {
        console.log('🌙 Switching to dark...');
        window.clickDarkButton();
    }
    
    setTimeout(() => {
        const newTheme = document.documentElement.getAttribute('data-theme');
        console.log('New theme:', newTheme);
        console.log('✅ Theme toggle test completed!');
    }, 100);
};
