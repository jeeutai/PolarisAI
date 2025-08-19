/**
 * POLARIS AI - Main JavaScript File
 * Korean-optimized AI Assistant
 */

class PolarisAI {
    constructor() {
        this.currentTheme = localStorage.getItem('theme') || 'light';
        this.currentUser = null;
        this.notifications = [];
        this.settings = this.loadSettings();
        
        this.init();
    }
    
    init() {
        this.initTheme();
        this.initEventListeners();
        this.initTooltips();
        this.initNotifications();
        this.loadUserSettings();
        
        // Initialize Puter.js if available
        if (typeof puter !== 'undefined') {
            this.initPuterJS();
        }
        
        console.log('POLARIS AI initialized successfully');
    }
    
    // Theme Management
    initTheme() {
        document.documentElement.setAttribute('data-theme', this.currentTheme);
        this.updateThemeIcon();
    }
    
    toggleTheme() {
        this.currentTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', this.currentTheme);
        localStorage.setItem('theme', this.currentTheme);
        this.updateThemeIcon();
        
        this.showNotification('테마가 변경되었습니다', 'success');
    }
    
    updateThemeIcon() {
        const themeIcon = document.getElementById('themeIcon');
        if (themeIcon) {
            themeIcon.className = this.currentTheme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
        }
    }
    
    // Event Listeners
    initEventListeners() {
        // Theme toggle
        const themeToggle = document.getElementById('themeToggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggleTheme());
        }
        
        // Settings modal
        const saveSettingsBtn = document.getElementById('saveSettings');
        if (saveSettingsBtn) {
            saveSettingsBtn.addEventListener('click', () => this.saveSettings());
        }
        
        // Auto-resize textareas
        document.querySelectorAll('textarea').forEach(textarea => {
            this.autoResizeTextarea(textarea);
        });
        
        // Form validation
        document.querySelectorAll('form').forEach(form => {
            form.addEventListener('submit', this.handleFormSubmit.bind(this));
        });
        
        // Loading overlay close
        document.addEventListener('click', (e) => {
            if (e.target.matches('.loading-overlay')) {
                this.hideLoadingOverlay();
            }
        });
        
        // Keyboard shortcuts
        document.addEventListener('keydown', this.handleKeyboardShortcuts.bind(this));
        
        // Online/Offline status
        window.addEventListener('online', () => {
            this.showNotification('인터넷 연결이 복원되었습니다', 'success');
        });
        
        window.addEventListener('offline', () => {
            this.showNotification('인터넷 연결이 끊어졌습니다', 'warning');
        });
        
        // Page visibility
        document.addEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
    }
    
    // Auto-resize textarea
    autoResizeTextarea(textarea) {
        const adjustHeight = () => {
            textarea.style.height = 'auto';
            textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px';
        };
        
        textarea.addEventListener('input', adjustHeight);
        textarea.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.shiftKey) {
                setTimeout(adjustHeight, 0);
            }
        });
        
        // Initial adjustment
        adjustHeight();
    }
    
    // Form handling
    handleFormSubmit(e) {
        const form = e.target;
        
        // Add was-validated class for Bootstrap validation
        if (!form.checkValidity()) {
            e.preventDefault();
            e.stopPropagation();
            form.classList.add('was-validated');
            
            // Focus on first invalid field
            const firstInvalid = form.querySelector(':invalid');
            if (firstInvalid) {
                firstInvalid.focus();
            }
            
            return false;
        }
    }
    
    // Keyboard shortcuts
    handleKeyboardShortcuts(e) {
        // Ctrl + Enter in textareas to submit form
        if (e.ctrlKey && e.key === 'Enter') {
            const activeElement = document.activeElement;
            if (activeElement.tagName === 'TEXTAREA') {
                const form = activeElement.closest('form');
                if (form) {
                    form.dispatchEvent(new Event('submit'));
                }
            }
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            const activeModal = document.querySelector('.modal.show');
            if (activeModal) {
                const modal = bootstrap.Modal.getInstance(activeModal);
                if (modal) modal.hide();
            }
        }
        
        // Ctrl + / for help (future feature)
        if (e.ctrlKey && e.key === '/') {
            e.preventDefault();
            this.showHelp();
        }
    }
    
    // Visibility change handler
    handleVisibilityChange() {
        if (document.visibilityState === 'visible') {
            // Resume any paused activities
            this.resumeActivities();
        } else {
            // Pause activities when tab is not visible
            this.pauseActivities();
        }
    }
    
    // Initialize Bootstrap tooltips
    initTooltips() {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"], [title]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            if (!tooltipTriggerEl.hasAttribute('data-bs-toggle')) {
                tooltipTriggerEl.setAttribute('data-bs-toggle', 'tooltip');
            }
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // Notification system
    initNotifications() {
        // Check if notifications are supported
        if ('Notification' in window) {
            if (Notification.permission === 'default') {
                Notification.requestPermission();
            }
        }
    }
    
    showNotification(message, type = 'info', duration = 5000) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = `
            top: 20px;
            right: 20px;
            z-index: 9999;
            min-width: 300px;
            max-width: 400px;
            animation: slideInRight 0.3s ease-out;
        `;
        
        notification.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="fas fa-${this.getNotificationIcon(type)} me-2"></i>
                <span>${message}</span>
                <button type="button" class="btn-close ms-auto" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Auto-remove after duration
        setTimeout(() => {
            if (notification.parentElement) {
                notification.style.animation = 'slideOutRight 0.3s ease-in';
                setTimeout(() => {
                    if (notification.parentElement) {
                        notification.remove();
                    }
                }, 300);
            }
        }, duration);
        
        // Browser notification for important messages
        if (type === 'success' || type === 'error') {
            this.showBrowserNotification(message, type);
        }
        
        return notification;
    }
    
    getNotificationIcon(type) {
        const icons = {
            success: 'check-circle',
            error: 'exclamation-triangle',
            warning: 'exclamation-circle',
            info: 'info-circle'
        };
        return icons[type] || 'info-circle';
    }
    
    showBrowserNotification(message, type) {
        if ('Notification' in window && Notification.permission === 'granted') {
            const notification = new Notification('POLARIS AI', {
                body: message,
                icon: '/static/images/polaris-icon.png', // Add icon if available
                badge: '/static/images/polaris-badge.png', // Add badge if available
                tag: 'polaris-ai'
            });
            
            setTimeout(() => notification.close(), 5000);
        }
    }
    
    // Loading overlay
    showLoadingOverlay(message = 'AI가 응답을 생성하고 있습니다...') {
        const overlay = document.getElementById('loadingOverlay');
        const loadingText = document.getElementById('loadingText');
        
        if (overlay && loadingText) {
            loadingText.textContent = message;
            overlay.classList.add('show');
            document.body.style.overflow = 'hidden';
        }
    }
    
    hideLoadingOverlay() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.classList.remove('show');
            document.body.style.overflow = '';
        }
    }
    
    // Settings management
    loadSettings() {
        const defaultSettings = {
            defaultModel: 'gpt-4o',
            notifications: true,
            theme: 'light',
            fontSize: 'medium',
            language: 'ko',
            autoSave: true,
            soundEnabled: true
        };
        
        const savedSettings = localStorage.getItem('polarisAISettings');
        return savedSettings ? { ...defaultSettings, ...JSON.parse(savedSettings) } : defaultSettings;
    }
    
    saveSettings() {
        // Collect settings from modal
        const modalSettings = {};
        
        // Theme settings
        const themeRadios = document.querySelectorAll('input[name="theme"]');
        themeRadios.forEach(radio => {
            if (radio.checked) {
                modalSettings.theme = radio.id.replace('Theme', '').toLowerCase();
            }
        });
        
        // Default model
        const defaultModel = document.getElementById('defaultModel');
        if (defaultModel) {
            modalSettings.defaultModel = defaultModel.value;
        }
        
        // Notifications
        const notifications = document.getElementById('notifications');
        if (notifications) {
            modalSettings.notifications = notifications.checked;
        }
        
        // Update settings
        this.settings = { ...this.settings, ...modalSettings };
        localStorage.setItem('polarisAISettings', JSON.stringify(this.settings));
        
        // Apply theme if changed
        if (modalSettings.theme && modalSettings.theme !== this.currentTheme) {
            this.currentTheme = modalSettings.theme;
            this.initTheme();
        }
        
        this.showNotification('설정이 저장되었습니다', 'success');
        
        // Close modal
        const settingsModal = bootstrap.Modal.getInstance(document.getElementById('settingsModal'));
        if (settingsModal) {
            settingsModal.hide();
        }
    }
    
    loadUserSettings() {
        // Apply saved settings to UI
        const defaultModel = document.getElementById('defaultModel');
        if (defaultModel) {
            defaultModel.value = this.settings.defaultModel;
        }
        
        const notifications = document.getElementById('notifications');
        if (notifications) {
            notifications.checked = this.settings.notifications;
        }
        
        // Set theme radio
        const themeRadio = document.getElementById(this.settings.theme + 'Theme');
        if (themeRadio) {
            themeRadio.checked = true;
        }
    }
    
    // Puter.js Integration
    initPuterJS() {
        try {
            console.log('Initializing Puter.js integration...');
            
            // Check if puter.ai is available
            if (typeof puter.ai !== 'undefined') {
                this.puterAI = puter.ai;
                console.log('Puter.js AI models available:', [
                    'gpt-4o', 'gpt-4.1', 'o1-mini', 'o3-mini',
                    'claude-3-7-sonnet', 'claude-sonnet-4',
                    'x-ai/grok-2', 'x-ai/grok-3', 'x-ai/grok-4'
                ]);
            }
            
            // Test basic functionality
            this.testPuterConnection();
            
        } catch (error) {
            console.error('Failed to initialize Puter.js:', error);
            this.showNotification('Puter.js 초기화에 실패했습니다', 'warning');
        }
    }
    
    async testPuterConnection() {
        try {
            // Simple test to verify connection
            if (this.puterAI) {
                console.log('Puter.js connection test passed');
                return true;
            }
        } catch (error) {
            console.error('Puter.js connection test failed:', error);
            return false;
        }
    }
    
    // AI Chat with Puter.js
    async chatWithPuter(message, model = 'gpt-4o') {
        try {
            if (!this.puterAI) {
                throw new Error('Puter.js not initialized');
            }
            
            // Use Puter.js for AI chat
            const response = await this.puterAI.chat(message, {
                model: model,
                stream: false // Set to true for streaming responses
            });
            
            return {
                success: true,
                response: response,
                model: model,
                reliability: this.calculateReliability(response),
                plagiarism: this.calculatePlagiarism(response)
            };
            
        } catch (error) {
            console.error('Puter.js chat error:', error);
            
            // Fallback to backend API
            return await this.fallbackToBackend(message, model);
        }
    }
    
    // Streaming chat with Puter.js
    async streamChatWithPuter(message, model = 'gpt-4o', onChunk = null) {
        try {
            if (!this.puterAI) {
                throw new Error('Puter.js not initialized');
            }
            
            const response = await this.puterAI.chat(message, {
                model: model,
                stream: true
            });
            
            let fullResponse = '';
            
            for await (const chunk of response) {
                const text = chunk?.text || '';
                fullResponse += text;
                
                if (onChunk && typeof onChunk === 'function') {
                    onChunk(text, fullResponse);
                }
            }
            
            return {
                success: true,
                response: fullResponse,
                model: model,
                reliability: this.calculateReliability(fullResponse),
                plagiarism: this.calculatePlagiarism(fullResponse)
            };
            
        } catch (error) {
            console.error('Puter.js streaming error:', error);
            return await this.fallbackToBackend(message, model);
        }
    }
    
    // Image generation with Puter.js
    async generateImageWithPuter(prompt) {
        try {
            if (!this.puterAI) {
                throw new Error('Puter.js not initialized');
            }
            
            const imageElement = await this.puterAI.txt2img(prompt);
            
            return {
                success: true,
                imageElement: imageElement,
                prompt: prompt
            };
            
        } catch (error) {
            console.error('Puter.js image generation error:', error);
            return {
                success: false,
                error: error.message
            };
        }
    }
    
    // Fallback to backend API
    async fallbackToBackend(message, model) {
        try {
            const response = await fetch('/api/chat/send', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    model: model,
                    session_id: this.getCurrentSessionId()
                })
            });
            
            if (!response.ok) {
                throw new Error('Backend API error');
            }
            
            return await response.json();
            
        } catch (error) {
            console.error('Backend fallback error:', error);
            return {
                success: false,
                error: 'AI 응답 생성 중 오류가 발생했습니다.'
            };
        }
    }
    
    // Utility functions
    calculateReliability(text) {
        // Simple reliability calculation
        let score = 0.7;
        
        if (/연구|논문|데이터|통계|실증/.test(text)) score += 0.1;
        if (/추정|예상|가능성|것으로 보임/.test(text)) score -= 0.1;
        if (/출처|참고|인용/.test(text)) score += 0.15;
        
        return Math.max(0, Math.min(1, score));
    }
    
    calculatePlagiarism(text) {
        // Simple plagiarism estimation
        const commonPhrases = (text.match(/(?:이러한|따라서|그러므로|또한|하지만)/g) || []).length;
        const totalSentences = (text.match(/[.!?]/g) || []).length;
        
        if (totalSentences === 0) return 0;
        
        return Math.min(0.3, commonPhrases / totalSentences * 0.5);
    }
    
    getCurrentSessionId() {
        return window.currentSessionId || null;
    }
    
    // Utility methods
    formatTime(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diffInMinutes = Math.floor((now - time) / 60000);
        
        if (diffInMinutes < 1) return '방금 전';
        if (diffInMinutes < 60) return `${diffInMinutes}분 전`;
        
        const diffInHours = Math.floor(diffInMinutes / 60);
        if (diffInHours < 24) return `${diffInHours}시간 전`;
        
        const diffInDays = Math.floor(diffInHours / 24);
        if (diffInDays < 7) return `${diffInDays}일 전`;
        
        return time.toLocaleDateString('ko-KR');
    }
    
    formatBytes(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }
    
    copyToClipboard(text) {
        if (navigator.clipboard) {
            navigator.clipboard.writeText(text).then(() => {
                this.showNotification('클립보드에 복사되었습니다', 'success', 2000);
            }).catch(() => {
                this.fallbackCopyToClipboard(text);
            });
        } else {
            this.fallbackCopyToClipboard(text);
        }
    }
    
    fallbackCopyToClipboard(text) {
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        
        try {
            document.execCommand('copy');
            this.showNotification('클립보드에 복사되었습니다', 'success', 2000);
        } catch (err) {
            this.showNotification('복사에 실패했습니다', 'error');
        } finally {
            document.body.removeChild(textArea);
        }
    }
    
    // Activity management
    resumeActivities() {
        // Resume any paused real-time features
        console.log('Resuming activities...');
    }
    
    pauseActivities() {
        // Pause real-time features to save resources
        console.log('Pausing activities...');
    }
    
    // Help system
    showHelp() {
        const helpModal = new bootstrap.Modal(document.createElement('div'));
        // Implement help modal content
        this.showNotification('도움말 기능은 곧 제공될 예정입니다', 'info');
    }
    
    // Error handling
    handleError(error, context = '') {
        console.error(`POLARIS AI Error ${context}:`, error);
        
        const errorMessage = error.message || '알 수 없는 오류가 발생했습니다.';
        this.showNotification(`오류: ${errorMessage}`, 'error');
        
        // Send error to analytics (if implemented)
        this.trackError(error, context);
    }
    
    trackError(error, context) {
        // Implement error tracking
        console.log('Error tracked:', { error, context, timestamp: new Date().toISOString() });
    }
}

// Initialize POLARIS AI when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Global instance
    window.polarisAI = new PolarisAI();
    
    // Global helper functions
    window.showLoadingOverlay = (message) => window.polarisAI.showLoadingOverlay(message);
    window.hideLoadingOverlay = () => window.polarisAI.hideLoadingOverlay();
    window.showNotification = (message, type, duration) => window.polarisAI.showNotification(message, type, duration);
    
    // Enhanced form handling for all pages
    document.querySelectorAll('form[data-ajax="true"]').forEach(form => {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(form);
            const data = Object.fromEntries(formData);
            
            try {
                const response = await fetch(form.action || window.location.pathname, {
                    method: form.method || 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    window.polarisAI.showNotification(result.message || '작업이 완료되었습니다.', 'success');
                    
                    if (result.redirect) {
                        setTimeout(() => {
                            window.location.href = result.redirect;
                        }, 1000);
                    }
                } else {
                    window.polarisAI.showNotification(result.message || '오류가 발생했습니다.', 'error');
                }
                
            } catch (error) {
                window.polarisAI.handleError(error, 'Form submission');
            }
        });
    });
    
    // Add loading states to buttons
    document.querySelectorAll('button[type="submit"]').forEach(button => {
        const form = button.closest('form');
        if (form) {
            form.addEventListener('submit', function() {
                button.disabled = true;
                const originalText = button.innerHTML;
                button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>처리 중...';
                
                setTimeout(() => {
                    button.disabled = false;
                    button.innerHTML = originalText;
                }, 5000); // Reset after 5 seconds as failsafe
            });
        }
    });
    
    // Initialize counter animations on scroll
    const observerOptions = {
        threshold: 0.5,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !entry.target.dataset.animated) {
                const counter = entry.target;
                const target = parseInt(counter.dataset.counter);
                const duration = 2000;
                const step = target / (duration / 16);
                let current = 0;
                
                counter.dataset.animated = 'true';
                
                const updateCounter = () => {
                    current += step;
                    if (current < target) {
                        counter.textContent = Math.floor(current);
                        requestAnimationFrame(updateCounter);
                    } else {
                        counter.textContent = target;
                    }
                };
                
                updateCounter();
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('[data-counter]').forEach(counter => {
        counterObserver.observe(counter);
    });
    
    console.log('POLARIS AI DOM handlers initialized');
});

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = PolarisAI;
}
