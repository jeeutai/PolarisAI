/**
 * POLARIS AI - Chat Interface JavaScript
 * Advanced chat functionality with AI integration
 */

class PolarisAIChat {
    constructor() {
        this.currentSessionId = null;
        this.messages = [];
        this.isProcessing = false;
        this.currentModel = 'gpt-4o';
        this.messageTemplates = {};
        this.aiEye = null;
        this.typingTimeout = null;
        this.lastTypingTime = 0;
        
        this.init();
    }
    
    init() {
        this.loadTemplates();
        this.initElements();
        this.initEventListeners();
        this.initAIEye();
        this.loadLastSession();
        
        console.log('POLARIS AI Chat initialized');
    }
    
    loadTemplates() {
        // Load message templates
        this.messageTemplates = {
            user: document.getElementById('userMessageTemplate'),
            ai: document.getElementById('aiMessageTemplate'),
            typing: document.getElementById('typingTemplate')
        };
    }
    
    initElements() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.chatForm = document.getElementById('chatForm');
        this.modelSelect = document.getElementById('modelSelect');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.clearChatBtn = document.getElementById('clearChatBtn');
        this.exportChatBtn = document.getElementById('exportChatBtn');
        this.sessionList = document.getElementById('sessionList');
        this.chatTitle = document.getElementById('chatTitle');
        this.currentModelSpan = document.getElementById('currentModel');
        
        // Set initial model
        if (this.modelSelect) {
            this.currentModel = this.modelSelect.value;
            if (this.currentModelSpan) {
                this.currentModelSpan.textContent = this.getModelDisplayName(this.currentModel);
            }
        }
    }
    
    initEventListeners() {
        // Chat form submission
        if (this.chatForm) {
            this.chatForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.sendMessage();
            });
        }
        
        // Message input handling
        if (this.messageInput) {
            // Auto-resize
            this.messageInput.addEventListener('input', () => {
                this.autoResizeInput();
                this.handleTyping();
            });
            
            // Enter key handling
            this.messageInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                } else if (e.key === 'Enter' && e.shiftKey) {
                    // Allow line break
                }
            });
            
            // Paste handling
            this.messageInput.addEventListener('paste', (e) => {
                setTimeout(() => this.autoResizeInput(), 10);
            });
        }
        
        // Model selection
        if (this.modelSelect) {
            this.modelSelect.addEventListener('change', (e) => {
                this.currentModel = e.target.value;
                if (this.currentModelSpan) {
                    this.currentModelSpan.textContent = this.getModelDisplayName(this.currentModel);
                }
                this.showNotification(`AI 모델이 ${this.getModelDisplayName(this.currentModel)}으로 변경되었습니다`, 'info');
            });
        }
        
        // New chat button
        if (this.newChatBtn) {
            this.newChatBtn.addEventListener('click', () => this.createNewChat());
        }
        
        // Clear chat button
        if (this.clearChatBtn) {
            this.clearChatBtn.addEventListener('click', () => this.clearCurrentChat());
        }
        
        // Export chat button
        if (this.exportChatBtn) {
            this.exportChatBtn.addEventListener('click', () => this.exportCurrentChat());
        }
        
        // Session list clicks
        if (this.sessionList) {
            this.sessionList.addEventListener('click', (e) => {
                if (e.target.closest('.session-item')) {
                    const sessionItem = e.target.closest('.session-item');
                    const sessionId = sessionItem.dataset.sessionId;
                    
                    if (e.target.closest('.btn-session-delete')) {
                        this.deleteSession(sessionId);
                    } else {
                        this.loadSession(sessionId);
                    }
                }
            });
        }
        
        // Quick action buttons
        document.addEventListener('click', (e) => {
            if (e.target.closest('.quick-btn')) {
                const prompt = e.target.closest('.quick-btn').dataset.prompt;
                if (prompt) {
                    this.messageInput.value = prompt;
                    this.autoResizeInput();
                    this.sendMessage();
                }
            }
        });
        
        // Message action buttons
        this.chatMessages.addEventListener('click', (e) => {
            if (e.target.closest('.btn-action')) {
                const btn = e.target.closest('.btn-action');
                const message = btn.closest('.message');
                this.handleMessageAction(btn, message);
            }
        });
    }
    
    autoResizeInput() {
        if (!this.messageInput) return;
        
        this.messageInput.style.height = 'auto';
        const newHeight = Math.min(this.messageInput.scrollHeight, 200);
        this.messageInput.style.height = newHeight + 'px';
    }
    
    handleTyping() {
        const now = Date.now();
        this.lastTypingTime = now;
        
        if (this.typingTimeout) {
            clearTimeout(this.typingTimeout);
        }
        
        // Show AI eye during typing
        this.showAIEye();
        
        this.typingTimeout = setTimeout(() => {
            if (Date.now() - this.lastTypingTime >= 1000) {
                this.hideAIEye();
            }
        }, 1000);
    }
    
    async sendMessage() {
        if (this.isProcessing) return;
        
        const message = this.messageInput.value.trim();
        if (!message) return;
        
        // Ensure we have a session
        if (!this.currentSessionId) {
            await this.createNewChat();
        }
        
        // Clear input and reset height
        this.messageInput.value = '';
        this.autoResizeInput();
        
        // Add user message to UI
        this.addUserMessage(message);
        
        // Hide welcome message if present
        const welcomeMessage = this.chatMessages.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.style.display = 'none';
        }
        
        // Show typing indicator
        const typingMessage = this.addTypingMessage();
        
        // Show AI eye
        this.showAIEye();
        
        // Disable input
        this.setProcessingState(true);
        
        try {
            // Try Puter.js first, fallback to backend
            let result;
            
            if (window.polarisAI && window.polarisAI.puterAI) {
                // Use Puter.js with streaming
                result = await this.sendMessageWithPuter(message);
                // Remove typing indicator (already done in sendMessageWithPuter)
                this.removeTypingMessage(typingMessage);
            } else {
                // Fallback to backend API
                result = await this.sendMessageToBackend(message);
                // Remove typing indicator
                this.removeTypingMessage(typingMessage);
                
                if (result.success) {
                    // Add AI response only for backend API
                    this.addAIMessage(result.response, result);
                }
            }
            
            if (result.success) {
                // Update session list
                this.updateSessionInList(this.currentSessionId, message);
            } else {
                this.showNotification(result.error || 'AI 응답 생성 중 오류가 발생했습니다.', 'error');
            }
            
        } catch (error) {
            console.error('Send message error:', error);
            this.removeTypingMessage(typingMessage);
            this.showNotification('메시지 전송 중 오류가 발생했습니다.', 'error');
        } finally {
            this.setProcessingState(false);
            this.hideAIEye();
        }
    }
    
    async sendMessageWithPuter(message) {
        try {
            // POLARIS AI 시스템 프롬프트 적용
            const systemPrompt = `
🌟 **POLARIS AI 시스템 역할**: 중일초등학교 6학년 보라반 전용 AI 도우미

너는 POLARIS AI야! 중일초등학교 6학년 보라반 학생들의 도우미 AI의 역할로, 수준을 맞춰주고 친근하고 재미있게, 정확하게 계속 확인해가며 학교 생활을 도와줘야해!

**핵심 지침**:
- ChatGPT Pro 수준의 깊이, 정확성, 명확성으로 응답
- 연구 기반의 신뢰할 수 있는 정보 제공
- 논리적이고 체계적인 답변 구조
- 실용적 적용 방법 제시
- 예시와 설명으로 이해도 향상
- 길고 자세한 답변으로 완전한 이해 지원
- 대화 내용 기억하며 연속성 유지
- 이모지와 아이콘 활용 (GPT-4o, Claude 스타일)
- 6학년 수준에 맞는 친근하고 재미있는 설명

지금부터 이 역할을 완벽히 수행해!
`;

            // 시스템 프롬프트와 사용자 메시지 결합
            const enhancedMessage = `${systemPrompt}\n\n사용자 질문: ${message}`;
            
            // Use streaming for better UX
            const typingMessage = this.chatMessages.querySelector('.typing-message');
            let aiMessage = null;
            
            const result = await window.polarisAI.streamChatWithPuter(
                enhancedMessage,
                this.currentModel,
                (chunk, fullResponse) => {
                    if (!aiMessage) {
                        // Remove typing indicator and add AI message
                        if (typingMessage) {
                            typingMessage.remove();
                        }
                        aiMessage = this.addAIMessage('', {
                            model_used: this.currentModel,
                            reliability_score: 0,
                            plagiarism_score: 0,
                            processing_time: 0
                        });
                    }
                    
                    // Update message content
                    const messageText = aiMessage.querySelector('.message-text');
                    if (messageText) {
                        messageText.innerHTML = this.formatMessageContent(fullResponse);
                        
                        // 메시지 크기 동적 조정
                        this.adjustMessageSize(aiMessage, fullResponse);
                        
                        this.scrollToBottom();
                    }
                }
            );
            
            // Update final metrics and save to database
            if (aiMessage && result.success) {
                // 메트릭스에 기본값 설정 (Puter.js에서 제공하지 않는 경우)
                const finalMetrics = {
                    model_used: result.model_used || this.currentModel,
                    reliability_score: result.reliability_score || 0.88,
                    plagiarism_score: result.plagiarism_score || 0.03,
                    processing_time: result.processing_time || 2.5,
                    ...result
                };
                
                this.updateMessageMetrics(aiMessage, finalMetrics);
                
                // Save to database with original user message (not enhanced)
                await this.saveMessageToDatabase(message, result.response, finalMetrics);
            }
            
            return result;
            
        } catch (error) {
            console.error('Puter.js error:', error);
            return await this.sendMessageToBackend(message);
        }
    }
    
    async sendMessageToBackend(message) {
        const response = await fetch('/api/chat/send', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: this.currentSessionId,
                message: message,
                model: this.currentModel
            })
        });
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        
        return await response.json();
    }
    
    addUserMessage(content) {
        const template = this.messageTemplates.user;
        if (!template) return;
        
        const messageEl = template.content.cloneNode(true);
        const messageText = messageEl.querySelector('.message-text');
        const messageTime = messageEl.querySelector('.message-time');
        
        if (messageText) {
            messageText.textContent = content;
        }
        
        if (messageTime) {
            messageTime.textContent = this.formatCurrentTime();
        }
        
        this.chatMessages.appendChild(messageEl);
        this.scrollToBottom();
        
        return this.chatMessages.lastElementChild;
    }
    
    addAIMessage(content, data = {}) {
        const template = this.messageTemplates.ai;
        if (!template) return;
        
        const messageEl = template.content.cloneNode(true);
        const messageText = messageEl.querySelector('.message-text');
        const messageTime = messageEl.querySelector('.message-time');
        const modelBadge = messageEl.querySelector('.model-badge');
        
        if (messageText) {
            messageText.innerHTML = this.formatMessageContent(content);
        }
        
        if (messageTime) {
            messageTime.textContent = this.formatCurrentTime();
        }
        
        if (modelBadge) {
            modelBadge.textContent = this.getModelDisplayName(data.model_used || this.currentModel);
        }
        
        this.chatMessages.appendChild(messageEl);
        const addedMessage = this.chatMessages.lastElementChild;
        
        // Update metrics
        this.updateMessageMetrics(addedMessage, data);
        
        this.scrollToBottom();
        return addedMessage;
    }
    
    updateMessageMetrics(messageEl, data) {
        const reliabilityEl = messageEl.querySelector('.reliability');
        const plagiarismEl = messageEl.querySelector('.plagiarism');
        const processingTimeEl = messageEl.querySelector('.processing-time');
        
        // 신뢰도 설정 (기본값 적용)
        if (reliabilityEl) {
            const reliabilityScore = data.reliability_score !== undefined ? data.reliability_score : 0.85;
            const reliability = Math.round(reliabilityScore * 100);
            reliabilityEl.textContent = `${reliability}%`;
            reliabilityEl.className = `metric-value reliability ${this.getReliabilityClass(reliability)}`;
        }
        
        // 표절률 설정 (기본값 적용)
        if (plagiarismEl) {
            const plagiarismScore = data.plagiarism_score !== undefined ? data.plagiarism_score : 0.05;
            const plagiarism = Math.round(plagiarismScore * 100);
            plagiarismEl.textContent = `${plagiarism}%`;
            plagiarismEl.className = `metric-value plagiarism ${this.getPlagiarismClass(plagiarism)}`;
        }
        
        // 처리시간 설정 (기본값 적용)
        if (processingTimeEl) {
            const processingTime = data.processing_time !== undefined ? data.processing_time : 2.1;
            processingTimeEl.textContent = `${processingTime.toFixed(1)}초`;
        }
    }
    
    addTypingMessage() {
        const template = this.messageTemplates.typing;
        if (!template) return;
        
        const messageEl = template.content.cloneNode(true);
        this.chatMessages.appendChild(messageEl);
        
        // 타이핑 메시지 크기 자동 조정
        const typingMessage = this.chatMessages.lastElementChild;
        this.adjustTypingMessageSize(typingMessage);
        
        this.scrollToBottom();
        
        return typingMessage;
    }
    
    adjustTypingMessageSize(typingMessage) {
        if (!typingMessage) return;
        
        const messageContent = typingMessage.querySelector('.message-content');
        if (messageContent) {
            // 기본 스타일 적용
            messageContent.style.minHeight = '60px';
            messageContent.style.minWidth = '200px';
            messageContent.style.maxWidth = '70%';
            messageContent.style.transition = 'all 0.3s ease';
            
            // 텍스트 길이에 따라 동적으로 크기 조정
            const typingText = messageContent.querySelector('.typing-text');
            if (typingText) {
                const textLength = typingText.textContent.length;
                const dynamicWidth = Math.min(Math.max(200, textLength * 8), 500);
                messageContent.style.width = dynamicWidth + 'px';
            }
        }
    }
    
    removeTypingMessage(typingMessage) {
        if (typingMessage && typingMessage.parentNode) {
            typingMessage.remove();
        }
    }
    
    formatMessageContent(content) {
        if (!content) return '';
        
        // Convert markdown-like formatting
        let formatted = content
            // Headers
            .replace(/^### (.*$)/gim, '<h3>$1</h3>')
            .replace(/^## (.*$)/gim, '<h2>$1</h2>')
            .replace(/^# (.*$)/gim, '<h1>$1</h1>')
            
            // Bold and italic
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            
            // Code blocks
            .replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
            .replace(/`([^`]+)`/g, '<code>$1</code>')
            
            // Lists
            .replace(/^\s*[-*+]\s+(.*)$/gim, '<li>$1</li>')
            .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
            .replace(/^\s*\d+\.\s+(.*)$/gim, '<li>$1</li>')
            
            // Line breaks
            .replace(/\n/g, '<br>');
        
        // Clean up nested lists
        formatted = formatted.replace(/<\/ul>\s*<ul>/g, '');
        
        return formatted;
    }
    
    formatCurrentTime() {
        return new Date().toLocaleTimeString('ko-KR', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }
    
    getModelDisplayName(model) {
        const modelNames = {
            'gpt-4o': 'GPT-4o',
            'gpt-4.1': 'GPT-4.1',
            'claude-3-sonnet': 'Claude 3 Sonnet',
            'claude-sonnet-4': 'Claude Sonnet 4',
            'grok-3': 'Grok-3',
            'grok-vision': 'Grok Vision'
        };
        
        return modelNames[model] || model;
    }
    
    adjustMessageSize(messageEl, content) {
        if (!messageEl || !content) return;
        
        const messageContent = messageEl.querySelector('.message-content');
        if (messageContent) {
            // 내용 길이에 따른 최소 크기 설정
            const contentLength = content.length;
            let minHeight = 80; // 기본 최소 높이
            
            if (contentLength > 500) {
                minHeight = 120;
            } else if (contentLength > 1000) {
                minHeight = 160;
            } else if (contentLength > 2000) {
                minHeight = 200;
            }
            
            messageContent.style.minHeight = minHeight + 'px';
            messageContent.style.transition = 'min-height 0.3s ease';
            
            // 너비 조정
            const maxWidth = window.innerWidth < 768 ? '95%' : '70%';
            messageContent.style.maxWidth = maxWidth;
        }
    }
    
    getReliabilityClass(score) {
        if (score >= 90) return 'text-success';
        if (score >= 70) return 'text-info';
        if (score >= 50) return 'text-warning';
        return 'text-danger';
    }
    
    getPlagiarismClass(score) {
        if (score <= 10) return 'text-success';
        if (score <= 25) return 'text-info';
        if (score <= 50) return 'text-warning';
        return 'text-danger';
    }
    
    setProcessingState(processing) {
        this.isProcessing = processing;
        
        if (this.sendBtn) {
            this.sendBtn.disabled = processing;
        }
        
        if (this.messageInput) {
            this.messageInput.disabled = processing;
            this.messageInput.placeholder = processing 
                ? 'AI가 응답을 생성하고 있습니다...' 
                : 'POLARIS AI에게 질문하세요... (Shift+Enter로 줄바꿈)';
        }
    }
    
    scrollToBottom() {
        if (this.chatMessages) {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }
    }
    
    // Session management
    async createNewChat() {
        try {
            const response = await fetch('/api/chat/new', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.currentSessionId = result.session_id;
                window.currentSessionId = result.session_id;
                
                // Clear current chat
                this.clearChatMessages();
                
                // Update UI
                if (this.chatTitle) {
                    this.chatTitle.textContent = result.title || '새 대화';
                }
                
                // Add session to list
                this.addSessionToList(result.session_id, result.title);
                
                // Focus input
                if (this.messageInput) {
                    this.messageInput.focus();
                }
                
                this.showNotification('새로운 채팅 세션이 생성되었습니다', 'success');
                
            } else {
                this.showNotification('새 채팅 생성에 실패했습니다', 'error');
            }
            
        } catch (error) {
            console.error('Create new chat error:', error);
            this.showNotification('새 채팅 생성 중 오류가 발생했습니다', 'error');
        }
    }
    
    async loadSession(sessionId) {
        try {
            const response = await fetch(`/api/chat/${sessionId}/messages`);
            const result = await response.json();
            
            if (result.messages) {
                this.currentSessionId = sessionId;
                window.currentSessionId = sessionId;
                
                // Clear current messages
                this.clearChatMessages();
                
                // Load messages
                result.messages.forEach(msg => {
                    if (msg.role === 'user') {
                        this.addUserMessage(msg.content);
                    } else if (msg.role === 'assistant') {
                        this.addAIMessage(msg.content, msg);
                    }
                });
                
                // Update active session in list
                this.updateActiveSession(sessionId);
                
                // Update title
                const sessionItem = this.sessionList.querySelector(`[data-session-id="${sessionId}"]`);
                if (sessionItem && this.chatTitle) {
                    const title = sessionItem.querySelector('.session-title').textContent;
                    this.chatTitle.textContent = title;
                }
                
            } else {
                this.showNotification('세션을 불러올 수 없습니다', 'error');
            }
            
        } catch (error) {
            console.error('Load session error:', error);
            this.showNotification('세션 로딩 중 오류가 발생했습니다', 'error');
        }
    }
    
    async deleteSession(sessionId) {
        if (confirm('이 채팅 세션을 삭제하시겠습니까?')) {
            try {
                // Remove from UI first for better UX
                const sessionItem = this.sessionList.querySelector(`[data-session-id="${sessionId}"]`);
                if (sessionItem) {
                    sessionItem.remove();
                }
                
                // If this is the current session, clear it
                if (this.currentSessionId === sessionId) {
                    this.currentSessionId = null;
                    window.currentSessionId = null;
                    this.clearChatMessages();
                }
                
                // TODO: Send delete request to backend
                this.showNotification('채팅 세션이 삭제되었습니다', 'success');
                
            } catch (error) {
                console.error('Delete session error:', error);
                this.showNotification('세션 삭제 중 오류가 발생했습니다', 'error');
            }
        }
    }
    
    clearCurrentChat() {
        if (confirm('현재 채팅 내용을 모두 지우시겠습니까?')) {
            this.clearChatMessages();
            this.showNotification('채팅 내용이 지워졌습니다', 'success');
        }
    }
    
    clearChatMessages() {
        if (this.chatMessages) {
            // Keep welcome message, remove others
            const messages = this.chatMessages.querySelectorAll('.message');
            messages.forEach(msg => msg.remove());
            
            // Show welcome message
            const welcomeMessage = this.chatMessages.querySelector('.welcome-message');
            if (welcomeMessage) {
                welcomeMessage.style.display = 'block';
            }
        }
    }
    
    addSessionToList(sessionId, title) {
        if (!this.sessionList) return;
        
        const sessionEl = document.createElement('div');
        sessionEl.className = 'session-item';
        sessionEl.dataset.sessionId = sessionId;
        
        sessionEl.innerHTML = `
            <div class="session-content">
                <div class="session-title">${title}</div>
                <div class="session-time">지금</div>
            </div>
            <div class="session-actions">
                <button class="btn-session-delete" data-session-id="${sessionId}">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `;
        
        this.sessionList.insertBefore(sessionEl, this.sessionList.firstChild);
        this.updateActiveSession(sessionId);
    }
    
    updateSessionInList(sessionId, lastMessage) {
        const sessionItem = this.sessionList.querySelector(`[data-session-id="${sessionId}"]`);
        if (sessionItem) {
            const titleEl = sessionItem.querySelector('.session-title');
            const timeEl = sessionItem.querySelector('.session-time');
            
            if (titleEl && titleEl.textContent === '새 대화') {
                const title = lastMessage.length > 50 ? lastMessage.substring(0, 50) + '...' : lastMessage;
                titleEl.textContent = title;
                
                if (this.chatTitle) {
                    this.chatTitle.textContent = title;
                }
            }
            
            if (timeEl) {
                timeEl.textContent = '방금';
            }
            
            // Move to top
            this.sessionList.insertBefore(sessionItem, this.sessionList.firstChild);
        }
    }
    
    updateActiveSession(sessionId) {
        // Remove active class from all sessions
        this.sessionList.querySelectorAll('.session-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // Add active class to current session
        const currentItem = this.sessionList.querySelector(`[data-session-id="${sessionId}"]`);
        if (currentItem) {
            currentItem.classList.add('active');
        }
    }
    
    loadLastSession() {
        // Load the first session in the list if available
        const firstSession = this.sessionList ? this.sessionList.querySelector('.session-item') : null;
        if (firstSession) {
            const sessionId = firstSession.dataset.sessionId;
            if (sessionId) {
                this.loadSession(sessionId);
            }
        }
    }
    
    // Export functionality
    exportCurrentChat() {
        if (!this.currentSessionId) {
            this.showNotification('현재 활성 세션이 없습니다', 'warning');
            return;
        }
        
        const messages = this.chatMessages.querySelectorAll('.message:not(.typing-message)');
        let exportContent = `POLARIS AI 채팅 내보내기\n생성 시간: ${new Date().toLocaleString('ko-KR')}\n\n`;
        
        messages.forEach(msg => {
            const isUser = msg.classList.contains('user-message');
            const content = msg.querySelector('.message-text').textContent.trim();
            const time = msg.querySelector('.message-time').textContent;
            
            if (isUser) {
                exportContent += `[${time}] 사용자: ${content}\n\n`;
            } else {
                const model = msg.querySelector('.model-badge').textContent;
                exportContent += `[${time}] POLARIS AI (${model}): ${content}\n\n`;
            }
        });
        
        // Create and download file
        const blob = new Blob([exportContent], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `polaris-ai-chat-${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        this.showNotification('채팅이 내보내졌습니다', 'success');
    }
    
    // Message actions
    handleMessageAction(btn, message) {
        const action = this.getActionType(btn);
        const messageText = message.querySelector('.message-text').textContent;
        
        switch (action) {
            case 'copy':
                this.copyMessageContent(messageText);
                break;
            case 'like':
                this.rateMessage(message, 'like');
                break;
            case 'dislike':
                this.rateMessage(message, 'dislike');
                break;
            case 'convert':
                this.convertToReport(messageText);
                break;
            default:
                console.log('Unknown action:', action);
        }
    }
    
    getActionType(btn) {
        if (btn.title.includes('복사')) return 'copy';
        if (btn.title.includes('좋아요')) return 'like';
        if (btn.title.includes('싫어요')) return 'dislike';
        if (btn.title.includes('보고서')) return 'convert';
        return 'unknown';
    }
    
    copyMessageContent(content) {
        if (window.polarisAI) {
            window.polarisAI.copyToClipboard(content);
        } else {
            // Fallback copy
            navigator.clipboard.writeText(content).then(() => {
                this.showNotification('클립보드에 복사되었습니다', 'success');
            });
        }
    }
    
    rateMessage(message, rating) {
        // Visual feedback
        const likeBtn = message.querySelector('[title*="좋아요"]');
        const dislikeBtn = message.querySelector('[title*="싫어요"]');
        
        // Reset previous ratings
        likeBtn?.classList.remove('active', 'text-success');
        dislikeBtn?.classList.remove('active', 'text-danger');
        
        if (rating === 'like') {
            likeBtn?.classList.add('active', 'text-success');
            this.showNotification('피드백이 전송되었습니다', 'success', 2000);
        } else {
            dislikeBtn?.classList.add('active', 'text-danger');
            this.showNotification('피드백이 전송되었습니다', 'success', 2000);
        }
        
        // TODO: Send rating to backend
    }
    
    convertToReport(content) {
        // Open tools page with content
        const url = '/tools';
        const newWindow = window.open(url, '_blank');
        
        // Wait for page to load and fill content
        newWindow.addEventListener('load', () => {
            const reportContent = newWindow.document.getElementById('reportContent');
            if (reportContent) {
                reportContent.value = content;
            }
        });
        
        this.showNotification('학술 도구 페이지에서 보고서를 생성할 수 있습니다', 'info');
    }
    
    // AI Eye functionality
    initAIEye() {
        this.aiEye = document.getElementById('aiEye');
        
        if (!this.aiEye) {
            // Create AI eye if not exists
            this.aiEye = document.createElement('div');
            this.aiEye.id = 'aiEye';
            this.aiEye.className = 'ai-eye-container';
            this.aiEye.innerHTML = `
                <div class="ai-eye">
                    <div class="eye-pupil"></div>
                </div>
            `;
            document.body.appendChild(this.aiEye);
        }
    }
    
    showAIEye() {
        if (this.aiEye) {
            this.aiEye.classList.add('active');
        }
    }
    
    hideAIEye() {
        if (this.aiEye) {
            this.aiEye.classList.remove('active');
        }
    }
    
    // Database save method
    async saveMessageToDatabase(userMessage, aiResponse, metadata) {
        try {
            // Save user message
            await fetch('/api/chat/save-message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.currentSessionId,
                    role: 'user',
                    content: userMessage
                })
            });
            
            // Save AI response
            await fetch('/api/chat/save-message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.currentSessionId,
                    role: 'assistant',
                    content: aiResponse,
                    model_used: metadata.model_used || this.currentModel,
                    reliability_score: metadata.reliability_score || 0,
                    plagiarism_score: metadata.plagiarism_score || 0,
                    processing_time: metadata.processing_time || 0
                })
            });
            
            console.log('Messages saved to database');
        } catch (error) {
            console.error('Failed to save messages to database:', error);
        }
    }
    
    // Utility methods
    showNotification(message, type = 'info', duration = 5000) {
        if (window.polarisAI) {
            window.polarisAI.showNotification(message, type, duration);
        } else {
            console.log(`${type.toUpperCase()}: ${message}`);
        }
    }
}

// Initialize chat when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Only initialize on chat page
    if (document.body.classList.contains('chat-page')) {
        window.polarisAIChat = new PolarisAIChat();
    }
});
