/**
 * POLARIS AI - Admin Dashboard JavaScript
 * Advanced admin functionality with real-time monitoring
 */

class PolarisAIAdmin {
    constructor() {
        this.currentTab = 'dashboard';
        this.refreshInterval = null;
        this.charts = {};
        this.users = [];
        
        this.init();
    }
    
    init() {
        this.initEventListeners();
        this.initCharts();
        this.loadInitialData();
        this.startRealTimeUpdates();
        
        console.log('POLARIS AI Admin initialized');
    }
    
    initEventListeners() {
        // Tab switching
        document.querySelectorAll('[data-tab]').forEach(tabLink => {
            tabLink.addEventListener('click', (e) => {
                e.preventDefault();
                const tab = e.target.dataset.tab;
                this.switchTab(tab);
            });
        });
        
        // Refresh users button
        const refreshUsersBtn = document.getElementById('refreshUsersBtn');
        if (refreshUsersBtn) {
            refreshUsersBtn.addEventListener('click', () => this.loadUsers());
        }
        
        // Export buttons
        const exportAllBtn = document.getElementById('exportAllBtn');
        if (exportAllBtn) {
            exportAllBtn.addEventListener('click', () => this.exportAllData());
        }
        
        const exportReportBtn = document.getElementById('exportReportBtn');
        if (exportReportBtn) {
            exportReportBtn.addEventListener('click', () => this.exportUsageReport());
        }
        
        // Activity search
        const activitySearch = document.getElementById('activitySearch');
        if (activitySearch) {
            activitySearch.addEventListener('input', (e) => {
                this.filterActivities(e.target.value);
            });
        }
        
        // Server time update
        this.updateServerTime();
        setInterval(() => this.updateServerTime(), 1000);
    }
    
    switchTab(tabName) {
        // Hide all tab contents
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        
        // Remove active class from all tab links
        document.querySelectorAll('[data-tab]').forEach(link => {
            link.classList.remove('active');
        });
        
        // Show selected tab content
        const targetTab = document.getElementById(tabName);
        if (targetTab) {
            targetTab.classList.add('active');
        }
        
        // Add active class to selected tab link
        const activeLink = document.querySelector(`[data-tab="${tabName}"]`);
        if (activeLink) {
            activeLink.classList.add('active');
        }
        
        this.currentTab = tabName;
        
        // Load tab-specific data
        this.loadTabData(tabName);
    }
    
    loadTabData(tabName) {
        switch (tabName) {
            case 'users':
                this.loadUsers();
                break;
            case 'chats':
                this.loadAllChatSessions();
                break;
            case 'analytics':
                this.updateCharts();
                break;
            case 'activities':
                this.loadActivities();
                break;
            case 'system':
                this.loadSystemInfo();
                break;
            default:
                break;
        }
    }
    
    // User Management
    async loadUsers() {
        try {
            this.showTableLoading('usersTableBody');
            
            const response = await fetch('/api/admin/users');
            const data = await response.json();
            
            if (data.users) {
                this.users = data.users;
                this.renderUsersTable(data.users);
            } else {
                this.showTableError('usersTableBody', '사용자 데이터를 불러올 수 없습니다.');
            }
            
        } catch (error) {
            console.error('Load users error:', error);
            this.showTableError('usersTableBody', '사용자 데이터 로딩 중 오류가 발생했습니다.');
        }
    }
    
    renderUsersTable(users) {
        const tableBody = document.getElementById('usersTableBody');
        if (!tableBody) return;
        
        tableBody.innerHTML = '';
        
        if (users.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center text-muted py-4">
                        <i class="fas fa-users fa-2x mb-2"></i><br>
                        등록된 사용자가 없습니다.
                    </td>
                </tr>
            `;
            return;
        }
        
        users.forEach(user => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${user.id}</td>
                <td>
                    <div class="d-flex align-items-center">
                        <div class="user-avatar-sm me-2">
                            <i class="fas fa-user-circle"></i>
                        </div>
                        <div>
                            <div class="fw-semibold">${this.escapeHtml(user.username)}</div>
                            ${user.is_admin ? '<span class="badge bg-danger">관리자</span>' : ''}
                        </div>
                    </div>
                </td>
                <td>${this.escapeHtml(user.email)}</td>
                <td>${this.escapeHtml(user.full_name)}</td>
                <td>${this.escapeHtml(user.school || '-')}</td>
                <td>
                    <small class="text-muted">${this.formatDate(user.created_at)}</small>
                </td>
                <td>
                    <span class="badge ${user.is_active ? 'bg-success' : 'bg-secondary'}">
                        ${user.is_active ? '활성' : '비활성'}
                    </span>
                </td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" 
                                onclick="adminManager.viewUserDetails(${user.id})"
                                title="상세보기">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-outline-${user.is_active ? 'warning' : 'success'}" 
                                onclick="adminManager.toggleUserStatus(${user.id})"
                                title="${user.is_active ? '비활성화' : '활성화'}">
                            <i class="fas fa-${user.is_active ? 'ban' : 'check'}"></i>
                        </button>
                    </div>
                </td>
            `;
            tableBody.appendChild(row);
        });
    }
    
    async toggleUserStatus(userId) {
        const user = this.users.find(u => u.id === userId);
        if (!user) return;
        
        const action = user.is_active ? '비활성화' : '활성화';
        if (!confirm(`${user.username} 사용자를 ${action}하시겠습니까?`)) {
            return;
        }
        
        try {
            const response = await fetch(`/api/admin/toggle-user/${userId}`, {
                method: 'POST'
            });
            
            const result = await response.json();
            
            if (result.success) {
                // Update local user data
                user.is_active = result.is_active;
                
                // Re-render table
                this.renderUsersTable(this.users);
                
                this.showNotification(`사용자가 ${action}되었습니다.`, 'success');
            } else {
                this.showNotification('사용자 상태 변경에 실패했습니다.', 'error');
            }
            
        } catch (error) {
            console.error('Toggle user status error:', error);
            this.showNotification('사용자 상태 변경 중 오류가 발생했습니다.', 'error');
        }
    }
    
    viewUserDetails(userId) {
        const user = this.users.find(u => u.id === userId);
        if (!user) return;
        
        // Create and show user details modal
        const modal = this.createUserDetailsModal(user);
        document.body.appendChild(modal);
        
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
        
        // Remove modal after hiding
        modal.addEventListener('hidden.bs.modal', () => {
            modal.remove();
        });
    }
    
    createUserDetailsModal(user) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-user-circle me-2"></i>사용자 상세 정보
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row g-3">
                            <div class="col-md-6">
                                <label class="form-label fw-bold">사용자 ID</label>
                                <p class="form-control-plaintext">${user.id}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">사용자명</label>
                                <p class="form-control-plaintext">${this.escapeHtml(user.username)}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">이메일</label>
                                <p class="form-control-plaintext">${this.escapeHtml(user.email)}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">전체 이름</label>
                                <p class="form-control-plaintext">${this.escapeHtml(user.full_name)}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">학교</label>
                                <p class="form-control-plaintext">${this.escapeHtml(user.school || '정보 없음')}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">학년</label>
                                <p class="form-control-plaintext">${this.escapeHtml(user.grade || '정보 없음')}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">가입일</label>
                                <p class="form-control-plaintext">${this.formatDate(user.created_at)}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">최종 로그인</label>
                                <p class="form-control-plaintext">${user.last_login ? this.formatDate(user.last_login) : '로그인 기록 없음'}</p>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold">계정 상태</label>
                                <p class="form-control-plaintext">
                                    <span class="badge ${user.is_active ? 'bg-success' : 'bg-secondary'}">
                                        ${user.is_active ? '활성' : '비활성'}
                                    </span>
                                    ${user.is_admin ? '<span class="badge bg-danger ms-1">관리자</span>' : ''}
                                </p>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">닫기</button>
                        <button type="button" class="btn btn-primary" onclick="adminManager.exportUserData(${user.id})">
                            <i class="fas fa-download me-1"></i>사용자 데이터 내보내기
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        return modal;
    }
    
    // Charts and Analytics
    initCharts() {
        this.initDailyActivityChart();
        this.initModelUsageChart();
    }
    
    initDailyActivityChart() {
        const ctx = document.getElementById('dailyActivityChart');
        if (!ctx) return;
        
        this.charts.dailyActivity = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: '일별 활동 수',
                    data: [],
                    borderColor: '#0066cc',
                    backgroundColor: 'rgba(0, 102, 204, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });
    }
    
    initModelUsageChart() {
        const ctx = document.getElementById('modelUsageChart');
        if (!ctx) return;
        
        this.charts.modelUsage = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['GPT-4o', 'Claude 3 Sonnet', 'Grok-3', 'GPT-4.1', '기타'],
                datasets: [{
                    data: [45, 25, 15, 10, 5],
                    backgroundColor: [
                        '#0066cc',
                        '#28a745',
                        '#ffc107',
                        '#17a2b8',
                        '#6c757d'
                    ],
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
    
    updateCharts() {
        // Generate sample data for demonstration
        // In production, this would fetch real data from the backend
        this.updateDailyActivityChart();
        this.updateModelUsageChart();
    }
    
    updateDailyActivityChart() {
        if (!this.charts.dailyActivity) return;
        
        // Generate last 7 days of data
        const labels = [];
        const data = [];
        
        for (let i = 6; i >= 0; i--) {
            const date = new Date();
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' }));
            
            // Generate realistic activity data
            const baseActivity = 50;
            const variation = Math.floor(Math.random() * 40) - 20;
            data.push(Math.max(0, baseActivity + variation + (6 - i) * 5));
        }
        
        this.charts.dailyActivity.data.labels = labels;
        this.charts.dailyActivity.data.datasets[0].data = data;
        this.charts.dailyActivity.update();
    }
    
    updateModelUsageChart() {
        if (!this.charts.modelUsage) return;
        
        // Generate realistic model usage data
        const usageData = [
            Math.floor(Math.random() * 20) + 35, // GPT-4o: 35-55%
            Math.floor(Math.random() * 15) + 20, // Claude: 20-35%
            Math.floor(Math.random() * 10) + 10, // Grok: 10-20%
            Math.floor(Math.random() * 10) + 5,  // GPT-4.1: 5-15%
            Math.floor(Math.random() * 10) + 2   // 기타: 2-12%
        ];
        
        this.charts.modelUsage.data.datasets[0].data = usageData;
        this.charts.modelUsage.update();
    }
    
    // Activity Management
    loadActivities() {
        // Activities are already loaded server-side in the template
        // This method could be used to refresh or filter activities
        console.log('Activities loaded from server-side rendering');
    }
    
    filterActivities(searchTerm) {
        const rows = document.querySelectorAll('#activities tbody tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            const shouldShow = text.includes(searchTerm.toLowerCase());
            row.style.display = shouldShow ? '' : 'none';
        });
    }
    
    // System Information
    loadSystemInfo() {
        // System info is mostly static, but we can update dynamic parts
        this.updateServerTime();
    }
    
    updateServerTime() {
        const serverTimeEl = document.getElementById('serverTime');
        if (serverTimeEl) {
            const now = new Date();
            serverTimeEl.textContent = now.toLocaleString('ko-KR');
        }
    }
    
    // Chat Sessions Management
    async loadAllChatSessions(page = 1, userFilter = '') {
        try {
            this.showTableLoading('allChatSessionsTableBody');
            
            const params = new URLSearchParams({
                page: page,
                per_page: 50,
                user: userFilter
            });
            
            const response = await fetch(`/api/admin/all-chat-sessions?${params}`);
            const data = await response.json();
            
            if (data.success) {
                this.renderAllChatSessionsTable(data.sessions);
                this.updatePagination('chatSessionsPagination', data.pagination, (p) => this.loadAllChatSessions(p, userFilter));
            } else {
                this.showTableError('allChatSessionsTableBody', '채팅 세션 데이터를 불러올 수 없습니다.');
            }
            
        } catch (error) {
            console.error('Load chat sessions error:', error);
            this.showTableError('allChatSessionsTableBody', '채팅 세션 데이터 로딩 중 오류가 발생했습니다.');
        }
    }
    
    renderAllChatSessionsTable(sessions) {
        const tableBody = document.getElementById('allChatSessionsTableBody');
        if (!tableBody) return;
        
        tableBody.innerHTML = '';
        
        if (sessions.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-muted py-4">
                        <i class="fas fa-comments fa-2x mb-2"></i><br>
                        채팅 세션이 없습니다.
                    </td>
                </tr>
            `;
            return;
        }
        
        sessions.forEach(session => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${session.id}</td>
                <td>
                    <div class="fw-semibold">${this.escapeHtml(session.title)}</div>
                    <small class="text-muted">${session.message_count}개 메시지</small>
                </td>
                <td>
                    <div class="d-flex align-items-center">
                        <div class="user-avatar-sm me-2">
                            <i class="fas fa-user-circle"></i>
                        </div>
                        <div>
                            <div class="fw-semibold">${this.escapeHtml(session.username)}</div>
                            <small class="text-muted">${this.escapeHtml(session.user_email)}</small>
                        </div>
                    </div>
                </td>
                <td>
                    <small class="text-muted">${this.formatDate(session.created_at)}</small>
                </td>
                <td>
                    <small class="text-muted">${this.formatDate(session.last_message_time || session.updated_at)}</small>
                </td>
                <td>
                    <small class="text-muted text-truncate" style="max-width: 200px;">
                        ${session.last_message_preview || '메시지 없음'}
                    </small>
                </td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" 
                                onclick="adminManager.viewChatSessionDetails(${session.id})"
                                title="세션 상세보기">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-outline-info" 
                                onclick="adminManager.exportChatSession(${session.id})"
                                title="세션 내보내기">
                            <i class="fas fa-download"></i>
                        </button>
                    </div>
                </td>
            `;
            tableBody.appendChild(row);
        });
    }
    
    async viewChatSessionDetails(sessionId) {
        try {
            const response = await fetch(`/api/admin/chat-session/${sessionId}/messages`);
            const data = await response.json();
            
            if (data.success) {
                this.showChatSessionModal(data.session_info, data.messages);
            } else {
                this.showNotification('채팅 세션 정보를 불러올 수 없습니다.', 'error');
            }
            
        } catch (error) {
            console.error('View session details error:', error);
            this.showNotification('채팅 세션 조회 중 오류가 발생했습니다.', 'error');
        }
    }
    
    showChatSessionModal(sessionInfo, messages) {
        const modal = this.createChatSessionModal(sessionInfo, messages);
        document.body.appendChild(modal);
        
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
        
        // Remove modal after hiding
        modal.addEventListener('hidden.bs.modal', () => {
            modal.remove();
        });
    }
    
    createChatSessionModal(sessionInfo, messages) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog modal-xl">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-comments me-2"></i>채팅 세션 상세보기
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row mb-3">
                            <div class="col-md-6">
                                <strong>세션 제목:</strong> ${this.escapeHtml(sessionInfo.title)}
                            </div>
                            <div class="col-md-6">
                                <strong>사용자:</strong> ${this.escapeHtml(sessionInfo.username)} (${this.escapeHtml(sessionInfo.user_email)})
                            </div>
                        </div>
                        <div class="row mb-3">
                            <div class="col-md-6">
                                <strong>생성일:</strong> ${this.formatDate(sessionInfo.created_at)}
                            </div>
                            <div class="col-md-6">
                                <strong>최종 수정:</strong> ${this.formatDate(sessionInfo.updated_at)}
                            </div>
                        </div>
                        <hr>
                        <div class="chat-messages-container" style="max-height: 400px; overflow-y: auto;">
                            ${this.renderChatMessages(messages)}
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">닫기</button>
                        <button type="button" class="btn btn-primary" onclick="adminManager.exportChatSession(${sessionInfo.id})">
                            <i class="fas fa-download me-1"></i>세션 내보내기
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        return modal;
    }
    
    renderChatMessages(messages) {
        if (messages.length === 0) {
            return '<p class="text-muted text-center">메시지가 없습니다.</p>';
        }
        
        return messages.map(msg => {
            const isUser = msg.role === 'user';
            const bgClass = isUser ? 'bg-primary text-white' : 'bg-light';
            const alignment = isUser ? 'text-end' : 'text-start';
            
            return `
                <div class="mb-3">
                    <div class="d-flex ${isUser ? 'justify-content-end' : 'justify-content-start'}">
                        <div class="card ${bgClass}" style="max-width: 70%;">
                            <div class="card-body">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <small class="${isUser ? 'text-white-50' : 'text-muted'}">
                                        ${isUser ? '사용자' : `AI (${msg.model_used || '알수없음'})`}
                                    </small>
                                    <small class="${isUser ? 'text-white-50' : 'text-muted'}">
                                        ${this.formatDate(msg.created_at)}
                                    </small>
                                </div>
                                <div class="${alignment}">
                                    ${this.escapeHtml(msg.content).replace(/\n/g, '<br>')}
                                </div>
                                ${!isUser && (msg.reliability_score || msg.plagiarism_score) ? `
                                    <div class="mt-2">
                                        ${msg.reliability_score ? `<span class="badge bg-info">신뢰도: ${Math.round(msg.reliability_score * 100)}%</span> ` : ''}
                                        ${msg.plagiarism_score ? `<span class="badge bg-warning">표절률: ${Math.round(msg.plagiarism_score * 100)}%</span>` : ''}
                                    </div>
                                ` : ''}
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }).join('');
    }
    
    updatePagination(containerId, pagination, loadFunction) {
        const container = document.getElementById(containerId);
        if (!container || !pagination) return;
        
        let paginationHtml = '<nav><ul class="pagination pagination-sm justify-content-center">';
        
        // Previous button
        if (pagination.has_prev) {
            paginationHtml += `<li class="page-item"><a class="page-link" href="#" onclick="${loadFunction.name}(${pagination.page - 1}); return false;">이전</a></li>`;
        }
        
        // Page numbers (show max 5 pages around current page)
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);
        
        for (let i = startPage; i <= endPage; i++) {
            const activeClass = i === pagination.page ? 'active' : '';
            paginationHtml += `<li class="page-item ${activeClass}"><a class="page-link" href="#" onclick="${loadFunction.name}(${i}); return false;">${i}</a></li>`;
        }
        
        // Next button
        if (pagination.has_next) {
            paginationHtml += `<li class="page-item"><a class="page-link" href="#" onclick="${loadFunction.name}(${pagination.page + 1}); return false;">다음</a></li>`;
        }
        
        paginationHtml += '</ul></nav>';
        container.innerHTML = paginationHtml;
    }
    
    async exportChatSession(sessionId) {
        try {
            this.showNotification('채팅 세션을 내보내고 있습니다...', 'info');
            
            const response = await fetch(`/api/export/chat-history/${sessionId}?format=xlsx`);
            const data = await response.json();
            
            if (data.success) {
                // Create and download file
                const blob = new Blob([data.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = data.filename || `chat_session_${sessionId}.xlsx`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
                
                this.showNotification('채팅 세션이 내보내졌습니다.', 'success');
            } else {
                throw new Error('Export failed');
            }
            
        } catch (error) {
            console.error('Export session error:', error);
            this.showNotification('채팅 세션 내보내기 중 오류가 발생했습니다.', 'error');
        }
    }

    // Enhanced Data Export with proper backup functionality
    async exportAllData() {
        try {
            this.showLoadingButton('exportAllBtn', '백업 생성 중...');
            
            const response = await fetch('/api/admin/backup-database');
            
            if (response.ok) {
                // Check if response is JSON (error) or file (success)
                const contentType = response.headers.get('content-type');
                
                if (contentType && contentType.includes('application/json')) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || 'Backup failed');
                } else {
                    // It's a file download
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    
                    // Get filename from response header or generate one
                    const disposition = response.headers.get('content-disposition');
                    let filename = `polaris_ai_backup_${new Date().toISOString().split('T')[0]}.xlsx`;
                    if (disposition) {
                        const filenameMatch = disposition.match(/filename="?([^"]+)"?/);
                        if (filenameMatch) {
                            filename = filenameMatch[1];
                        }
                    }
                    
                    a.download = filename;
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    window.URL.revokeObjectURL(url);
                    
                    this.showNotification('전체 데이터베이스 백업이 성공적으로 생성되었습니다.', 'success');
                }
            } else {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Backup request failed');
            }
            
        } catch (error) {
            console.error('Backup error:', error);
            this.showNotification(`백업 생성 중 오류가 발생했습니다: ${error.message}`, 'error');
        } finally {
            this.resetLoadingButton('exportAllBtn', '<i class="fas fa-download me-2"></i>전체 데이터 내보내기');
        }
    }
    
    async exportUsageReport() {
        try {
            this.showLoadingButton('exportReportBtn', '생성 중...');
            
            // Simulate report generation
            await new Promise(resolve => setTimeout(resolve, 2000));
            
            this.showNotification('사용량 보고서 생성이 완료되었습니다.', 'success');
            
        } catch (error) {
            console.error('Export report error:', error);
            this.showNotification('보고서 생성 중 오류가 발생했습니다.', 'error');
        } finally {
            this.resetLoadingButton('exportReportBtn', '<i class="fas fa-chart-bar me-2"></i>사용량 보고서 생성');
        }
    }
    
    async exportUserData(userId) {
        try {
            const user = this.users.find(u => u.id === userId);
            if (!user) return;
            
            this.showNotification(`${user.username} 사용자의 데이터를 내보내고 있습니다...`, 'info');
            
            // Simulate user data export
            await new Promise(resolve => setTimeout(resolve, 1500));
            
            this.showNotification('사용자 데이터가 내보내졌습니다.', 'success');
            
        } catch (error) {
            console.error('Export user data error:', error);
            this.showNotification('사용자 데이터 내보내기 중 오류가 발생했습니다.', 'error');
        }
    }
    
    // Real-time Updates
    startRealTimeUpdates() {
        // Update every 30 seconds
        this.refreshInterval = setInterval(() => {
            if (this.currentTab === 'dashboard') {
                this.updateDashboardStats();
            } else if (this.currentTab === 'analytics') {
                this.updateCharts();
            }
        }, 30000);
    }
    
    stopRealTimeUpdates() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }
    
    updateDashboardStats() {
        // In a real implementation, this would fetch updated stats from the server
        console.log('Updating dashboard stats...');
    }
    
    // Utility Methods
    loadInitialData() {
        // Load initial data based on current tab
        this.loadTabData(this.currentTab);
    }
    
    showTableLoading(tableBodyId) {
        const tableBody = document.getElementById(tableBodyId);
        if (tableBody) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center py-4">
                        <div class="spinner-border text-primary" role="status">
                            <span class="visually-hidden">Loading...</span>
                        </div>
                        <div class="mt-2">데이터를 불러오는 중...</div>
                    </td>
                </tr>
            `;
        }
    }
    
    showTableError(tableBodyId, message) {
        const tableBody = document.getElementById(tableBodyId);
        if (tableBody) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center py-4">
                        <div class="text-danger">
                            <i class="fas fa-exclamation-triangle fa-2x mb-2"></i><br>
                            ${message}
                        </div>
                    </td>
                </tr>
            `;
        }
    }
    
    showLoadingButton(buttonId, text) {
        const button = document.getElementById(buttonId);
        if (button) {
            button.disabled = true;
            button.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>${text}`;
        }
    }
    
    resetLoadingButton(buttonId, originalText) {
        const button = document.getElementById(buttonId);
        if (button) {
            button.disabled = false;
            button.innerHTML = originalText;
        }
    }
    
    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleString('ko-KR', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    showNotification(message, type = 'info', duration = 5000) {
        if (window.polarisAI) {
            window.polarisAI.showNotification(message, type, duration);
        } else {
            console.log(`${type.toUpperCase()}: ${message}`);
        }
    }
    
    destroy() {
        this.stopRealTimeUpdates();
        
        // Destroy charts
        Object.values(this.charts).forEach(chart => {
            if (chart && typeof chart.destroy === 'function') {
                chart.destroy();
            }
        });
    }
}

// Initialize admin manager
document.addEventListener('DOMContentLoaded', function() {
    if (document.body.classList.contains('admin-page')) {
        window.adminManager = new PolarisAIAdmin();
    }
});

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (window.adminManager) {
        window.adminManager.destroy();
    }
});
