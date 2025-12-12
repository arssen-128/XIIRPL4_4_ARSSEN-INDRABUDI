/* Simple Theme Handler - Rebuilt from Scratch */

class SimpleTheme {
    constructor() {
        this.init();
    }

    init() {
        console.log('🎨 Simple Theme System Initializing...');
        
        // Set initial theme
        this.setInitialTheme();
        
        // Setup button listeners
        this.setupButtons();
        
        console.log('✅ Simple Theme System Ready!');
    }

    setInitialTheme() {
        // Get saved theme or use system preference
        const savedTheme = localStorage.getItem('theme');
        const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        const initialTheme = savedTheme || (systemDark ? 'dark' : 'light');
        
        console.log(`🚀 Setting initial theme with Earth rotation: ${initialTheme}`);
        
        // Set initial theme immediately (without animation for first load)
        document.documentElement.setAttribute('data-theme', initialTheme);
        document.body.setAttribute('data-theme', initialTheme);
        
        // Apply theme with proper button states
        this.applyTheme(initialTheme);
    }

    setupButtons() {
        const lightBtn = document.getElementById('themeLightBtn');
        const darkBtn = document.getElementById('themeDarkBtn');
        
        console.log('🔍 Theme buttons:', { 
            light: !!lightBtn, 
            dark: !!darkBtn 
        });

        if (lightBtn) {
            lightBtn.addEventListener('click', () => {
                console.log('🌞 Light button clicked!');
                this.switchToLight();
            });
        }

        if (darkBtn) {
            darkBtn.addEventListener('click', () => {
                console.log('🌙 Dark button clicked!');
                this.switchToDark();
            });
        }
    }

    switchToLight() {
        console.log('🌞 Switching to light theme...');
        this.applyTheme('light');
    }

    switchToDark() {
        console.log('🌙 Switching to dark theme...');
        this.applyTheme('dark');
    }

    applyTheme(theme) {
        console.log(`🎨 Applying theme with Earth rotation: ${theme}`);
        
        // Set data attribute on both html and body for Earth rotation effect
        document.documentElement.setAttribute('data-theme', theme);
        document.body.setAttribute('data-theme', theme);
        
        // Save to localStorage
        localStorage.setItem('theme', theme);
        
        // Update button states
        this.updateButtonStates(theme);
        
        // Log final state with Earth rotation emoji
        const rotationEmoji = theme === 'dark' ? '🌍➡️🌚' : '🌚➡️🌍';
        console.log(`✅ Theme applied with rotation: ${theme} ${rotationEmoji}`);
        console.log('📊 Current state:', {
            dataTheme: document.documentElement.getAttribute('data-theme'),
            bodyTheme: document.body.getAttribute('data-theme'),
            savedTheme: localStorage.getItem('theme')
        });
    }

    updateButtonStates(theme) {
        const lightBtn = document.getElementById('themeLightBtn');
        const darkBtn = document.getElementById('themeDarkBtn');

        if (lightBtn && darkBtn) {
            // Remove active from both
            lightBtn.classList.remove('active');
            darkBtn.classList.remove('active');

            // Add active to current theme
            if (theme === 'light') {
                lightBtn.classList.add('active');
            } else {
                darkBtn.classList.add('active');
            }

            console.log('🎯 Button states updated:', {
                light: lightBtn.classList.contains('active'),
                dark: darkBtn.classList.contains('active')
            });
        }
    }


    // Debug methods
    getCurrentTheme() {
        return document.documentElement.getAttribute('data-theme');
    }

    debug() {
        console.log('🔍 Theme Debug Info:');
        console.log('Current theme:', this.getCurrentTheme());
        console.log('Saved theme:', localStorage.getItem('theme'));
        console.log('System prefers dark:', window.matchMedia('(prefers-color-scheme: dark)').matches);
        
        const lightBtn = document.getElementById('themeLightBtn');
        const darkBtn = document.getElementById('themeDarkBtn');
        console.log('Button states:', {
            light: lightBtn?.classList.contains('active'),
            dark: darkBtn?.classList.contains('active')
        });
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.simpleTheme = new SimpleTheme();
    
    // Add debug functions to window for testing
    window.switchToLight = () => window.simpleTheme.switchToLight();
    window.switchToDark = () => window.simpleTheme.switchToDark();
    window.debugTheme = () => window.simpleTheme.debug();
    window.testToggle = () => {
        const current = window.simpleTheme.getCurrentTheme();
        console.log(`🌍 Testing Earth rotation toggle from ${current}`);
        if (current === 'dark') {
            console.log('🌚➡️🌍 Rotating to light side...');
            window.simpleTheme.switchToLight();
        } else {
            console.log('🌍➡️🌚 Rotating to dark side...');
            window.simpleTheme.switchToDark();
        }
    };
    
    // Test Earth rotation effect
    window.testEarthRotation = () => {
        console.log('🌍 Testing Earth rotation animation...');
        let count = 0;
        const interval = setInterval(() => {
            window.testToggle();
            count++;
            if (count >= 4) {
                clearInterval(interval);
                console.log('🎉 Earth rotation test completed!');
            }
        }, 1500);
    };
});

console.log('📄 Simple Theme Script Loaded');
