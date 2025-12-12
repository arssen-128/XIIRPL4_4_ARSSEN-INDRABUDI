// Enhanced Input Handler - Multi-line input dengan auto-resize
class EnhancedInputHandler {
    constructor() {
        this.maxCharsPerLine = 140;
        this.maxTotalChars = 1000;
        this.maxLines = 10;
        this.autoResize = true;
        this.lineBreakChar = '\n';
        this.messageCounter = 0;
        
        this.init();
    }
    
    init() {
        this.enhanceExistingInputs();
        this.bindAdvancedEvents();
        this.logSuccess();
    }
    
    enhanceExistingInputs() {
        const inputs = document.querySelectorAll('.message-input');
        inputs.forEach(input => {
            this.enhanceInput(input);
        });
    }
    
    enhanceInput(input) {
        // Pastikan input adalah textarea
        if (input.tagName.toLowerCase() !== 'textarea') {
            return;
        }
        
        // Tambahkan class untuk enhanced functionality
        input.classList.add('enhanced-input');
        
        // Set properties untuk multi-line support
        input.setAttribute('wrap', 'soft');
        input.style.resize = 'none';
        input.style.overflowX = 'hidden';
        input.style.whiteSpace = 'pre-wrap';
        input.style.wordWrap = 'break-word';
        input.style.wordBreak = 'break-word';
        
        // Bind events untuk enhanced functionality
        this.bindInputEvents(input);
    }
    
    bindInputEvents(input) {
        // Enhanced keydown handler
        input.addEventListener('keydown', (e) => {
            this.handleEnhancedKeyDown(e, input);
        });
        
        // Enhanced input handler
        input.addEventListener('input', (e) => {
            this.handleEnhancedInput(e, input);
        });
        
        // Paste handler
        input.addEventListener('paste', (e) => {
            setTimeout(() => {
                this.handleEnhancedInput(e, input);
            }, 10);
        });
    }
    
    handleEnhancedKeyDown(event, input) {
        if (event.key === 'Enter') {
            if (event.shiftKey) {
                // Shift+Enter = new line
                // Biarkan default behavior, tapi pastikan auto-resize
                setTimeout(() => {
                    this.autoResizeInput(input);
                }, 0);
                return true;
            } else {
                // Enter = send message
                event.preventDefault();
                if (window.chatHandler && !window.chatHandler.isProcessing) {
                    window.chatHandler.sendMessage();
                }
            }
        } else if (event.key === 'Tab') {
            // Tab = indent (optional)
            event.preventDefault();
            this.insertTextAtCursor(input, '    ');
        }
    }
    
    handleEnhancedInput(event, input) {
        // Auto-resize
        this.autoResizeInput(input);
        
        // Normalize line breaks
        this.normalizeLineBreaks(input);
        
        // Update visual feedback (jika diperlukan)
        this.updateInputStatus(input);
    }
    
    autoResizeInput(input) {
        // Reset height untuk calculate yang benar
        input.style.height = 'auto';
        
        // Calculate new height berdasarkan content
        const scrollHeight = input.scrollHeight;
        const minHeight = 40;
        const maxHeight = 200;
        
        // Apply height dengan batasan min/max
        let newHeight = Math.max(scrollHeight, minHeight);
        newHeight = Math.min(newHeight, maxHeight);
        
        input.style.height = newHeight + 'px';
        
        // Show vertical scrollbar jika content exceed maxHeight
        if (scrollHeight > maxHeight) {
            input.style.overflowY = 'auto';
        } else {
            input.style.overflowY = 'hidden';
        }
        
        // Ensure text wrapping is maintained
        input.style.whiteSpace = 'pre-wrap';
        input.style.wordWrap = 'break-word';
    }
    
    insertTextAtCursor(input, text) {
        const start = input.selectionStart;
        const end = input.selectionEnd;
        const value = input.value;
        
        input.value = value.substring(0, start) + text + value.substring(end);
        input.selectionStart = input.selectionEnd = start + text.length;
        
        this.autoResizeInput(input);
    }
    
    normalizeLineBreaks(input) {
        let value = input.value;
        
        // Normalize line breaks
        value = value.replace(/\r\n/g, '\n');  // Windows
        value = value.replace(/\r/g, '\n');    // Mac (old)
        
        // Hapus multiple consecutive line breaks (max 2)
        value = value.replace(/\n{3,}/g, '\n\n');
        
        if (value !== input.value) {
            const cursorPos = input.selectionStart;
            input.value = value;
            input.selectionStart = input.selectionEnd = cursorPos;
        }
    }
    
    updateInputStatus(input) {
        const value = input.value;
        const charCount = value.length;
        const lineCount = this.countLines(value);
        
        // Remove existing status classes
        input.classList.remove('warning', 'error', 'success');
        
        // Add appropriate status class
        if (charCount >= this.maxTotalChars || lineCount >= this.maxLines) {
            input.classList.add('error');
        } else if (charCount > this.maxTotalChars * 0.8 || lineCount > this.maxLines * 0.8) {
            input.classList.add('warning');
        } else if (charCount > 0) {
            input.classList.add('success');
        }
    }
    
    countLines(text) {
        if (!text) return 1;
        return text.split('\n').length;
    }
    
    countWords(text) {
        if (!text) return 0;
        return text.trim().split(/\s+/).filter(word => word.length > 0).length;
    }
    
    bindAdvancedEvents() {
        // Listen untuk perubahan DOM (new inputs)
        if (typeof MutationObserver !== 'undefined') {
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    if (mutation.type === 'childList') {
                        mutation.addedNodes.forEach((node) => {
                            if (node.nodeType === Node.ELEMENT_NODE) {
                                const inputs = node.querySelectorAll ? node.querySelectorAll('.message-input') : [];
                                inputs.forEach(input => {
                                    if (!input.classList.contains('enhanced-input')) {
                                        this.enhanceInput(input);
                                    }
                                });
                            }
                        });
                    }
                });
            });
            
            observer.observe(document.body, {
                childList: true,
                subtree: true
            });
        }
    }
    
    // Public methods
    enhanceAllInputs() {
        this.enhanceExistingInputs();
    }
    
    getInputStats(input) {
        if (!input) return null;
        
        const text = input.value;
        return {
            charCount: text.length,
            lineCount: this.countLines(text),
            wordCount: this.countWords(text),
            maxChars: this.maxTotalChars,
            maxLines: this.maxLines
        };
    }
    
    logSuccess() {
        console.log('✅ Enhanced Input Handler initialized successfully!');
        console.log('Features:');
        console.log('- Enhanced multi-line input support');
        console.log('- Shift+Enter for new line, Enter to send');
        console.log('- Auto-resize with proper text wrapping');
        console.log('- Smart line break normalization');
        console.log('- Input status feedback');
        console.log('- No more horizontal scroll issues!');
    }
}

// Auto-resize function untuk backward compatibility
function autoResize(textarea) {
    // Force horizontal scroll hidden
    textarea.style.overflowX = 'hidden';
    
    // Reset height untuk calculate yang benar
    textarea.style.height = "auto";
    
    // Calculate new height berdasarkan content
    const scrollHeight = textarea.scrollHeight;
    const minHeight = 44; // Slightly larger untuk better UX
    const maxHeight = 120; // Reduced untuk lebih compact
    
    // Apply height dengan batasan min/max
    let newHeight = Math.max(scrollHeight, minHeight);
    newHeight = Math.min(newHeight, maxHeight);
    
    textarea.style.height = newHeight + "px";
    
    // Show vertical scrollbar jika content exceed maxHeight
    if (scrollHeight > maxHeight) {
        textarea.style.overflowY = 'auto';
    } else {
        textarea.style.overflowY = 'hidden';
    }
    
    // Ensure text wrapping is maintained
    textarea.style.whiteSpace = 'pre-wrap';
    textarea.style.wordWrap = 'break-word';
}

// Initialize Enhanced Input Handler saat DOM ready
let enhancedInputHandler;
document.addEventListener('DOMContentLoaded', () => {
    enhancedInputHandler = new EnhancedInputHandler();
    
    // Enhance existing inputs
    setTimeout(() => {
        if (enhancedInputHandler) {
            enhancedInputHandler.enhanceAllInputs();
        }
        
        // Apply enhanced styling to all textareas
        const textareas = document.querySelectorAll('.message-input');
        textareas.forEach(textarea => {
            // Force initial styling untuk fix scrollbar issues
            textarea.style.overflowX = 'hidden !important';
            textarea.style.whiteSpace = 'pre-wrap';
            textarea.style.wordWrap = 'break-word';
            textarea.style.resize = 'none';
            textarea.style.boxSizing = 'border-box';
            
            // Apply auto-resize on load
            autoResize(textarea);
            
            // Enhanced input event listener
            textarea.addEventListener('input', function(e) {
                autoResize(this);
                // Allow desktop to grow taller when many lines
                if (window.innerWidth > 800) {
                    this.style.maxHeight = '400px';
                }
                // Prevent horizontal scrolling
                this.scrollLeft = 0;
            });
            
            // Enhanced paste event listener
            textarea.addEventListener('paste', function(e) {
                setTimeout(() => {
                    autoResize(this);
                    this.scrollLeft = 0;
                }, 10);
            });
            
            // Prevent horizontal scrolling on scroll events
            textarea.addEventListener('scroll', function(e) {
                this.scrollLeft = 0;
            });
        });
    }, 100);
});

// Global function untuk re-enhance inputs jika diperlukan
window.enhanceInputs = function() {
    if (enhancedInputHandler) {
        enhancedInputHandler.enhanceAllInputs();
    }
};

// Export for use in other modules
window.enhancedInputHandler = enhancedInputHandler;
