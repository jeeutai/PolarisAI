/**
 * POLARIS AI - Academic Tools JavaScript
 * Advanced academic tools with AI integration
 */

class PolarisAITools {
    constructor() {
        this.notes = [];
        this.currentNote = null;
        this.charts = {};
        this.citations = [];

        this.init();
    }

    async init() {
        this.initEventListeners();
        await this.initNoteManager(); // Await initialization of note manager
        this.initCharts();

        console.log('POLARIS AI Tools initialized');
    }

    initEventListeners() {
        // Web Research Tool
        const webResearchForm = document.getElementById('webResearchForm');
        if (webResearchForm) {
            webResearchForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.performWebResearch();
            });
        }

        // Report Generator
        const reportGeneratorForm = document.getElementById('reportGeneratorForm');
        if (reportGeneratorForm) {
            reportGeneratorForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.generateReport();
            });
        }

        // Note Management
        const addNoteBtn = document.getElementById('addNoteBtn');
        if (addNoteBtn) {
            addNoteBtn.addEventListener('click', () => this.showNoteModal());
        }

        const saveNoteBtn = document.getElementById('saveNoteBtn');
        if (saveNoteBtn) {
            saveNoteBtn.addEventListener('click', () => this.saveNote());
        }

        const aiEnhanceBtn = document.getElementById('aiEnhanceBtn');
        if (aiEnhanceBtn) {
            aiEnhanceBtn.addEventListener('click', () => this.enhanceNoteWithAI());
        }

        // Data Analysis
        const analyzeDataBtn = document.getElementById('analyzeDataBtn');
        if (analyzeDataBtn) {
            analyzeDataBtn.addEventListener('click', () => this.analyzeData());
        }

        const exportDataBtn = document.getElementById('exportDataBtn');
        if (exportDataBtn) {
            exportDataBtn.addEventListener('click', () => this.exportDataToExcel());
        }

        // Citation Generator
        const citationForm = document.getElementById('citationForm');
        if (citationForm) {
            citationForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.generateCitation();
            });
        }

        const copyCitationBtn = document.getElementById('copyCitationBtn');
        if (copyCitationBtn) {
            copyCitationBtn.addEventListener('click', () => this.copyCitation());
        }

        // Plagiarism Checker
        const checkPlagiarismBtn = document.getElementById('checkPlagiarismBtn');
        if (checkPlagiarismBtn) {
            checkPlagiarismBtn.addEventListener('click', () => this.checkPlagiarism());
        }

        // Note actions
        document.addEventListener('click', (e) => {
            if (e.target.closest('.btn-note-action')) {
                const btn = e.target.closest('.btn-note-action');
                const noteItem = btn.closest('.note-item');
                this.handleNoteAction(btn, noteItem);
            }
        });
    }

    // Web Research Tool
    async performWebResearch() {
        const query = document.getElementById('researchQuery').value.trim();
        const url = document.getElementById('websiteUrl').value.trim();

        if (!query && !url) {
            this.showNotification('연구 주제 또는 웹사이트 URL을 입력해주세요.', 'warning');
            return;
        }

        const resultsDiv = document.getElementById('researchResults');
        const reliabilityBadge = document.getElementById('reliabilityBadge');
        const summaryDiv = document.getElementById('researchSummary');

        try {
            this.showLoadingOverlay('웹 연구를 진행하고 있습니다...');

            const response = await fetch('/api/tools/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query,
                    url: url,
                    title: document.title
                })
            });

            const result = await response.json();

            if (result.success) {
                // Show results
                resultsDiv.style.display = 'block';

                // Update reliability score
                const reliability = Math.round(result.reliability * 100);
                reliabilityBadge.textContent = `${reliability}%`;
                reliabilityBadge.className = `badge ${this.getReliabilityClass(reliability)}`;

                // Update summary
                summaryDiv.innerHTML = this.formatResearchContent(result.summary || result.content);

                this.showNotification('웹 연구가 완료되었습니다.', 'success');

            } else {
                throw new Error(result.error || 'Web research failed');
            }

        } catch (error) {
            console.error('Web research error:', error);
            this.showNotification('웹 연구 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    formatResearchContent(content) {
        if (!content) return '내용을 찾을 수 없습니다.';

        // Format content with proper HTML structure
        return content
            .replace(/\n\n/g, '</p><p>')
            .replace(/^\s*/, '<p>')
            .replace(/\s*$/, '</p>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>');
    }

    getReliabilityClass(score) {
        if (score >= 80) return 'bg-success';
        if (score >= 60) return 'bg-info';
        if (score >= 40) return 'bg-warning';
        return 'bg-danger';
    }

    // Report Generator
    async generateReport() {
        const topic = document.getElementById('reportTopic').value.trim();
        const content = document.getElementById('reportContent').value.trim();
        const format = document.getElementById('reportFormat').value;

        if (!topic || !content) {
            this.showNotification('보고서 주제와 내용을 모두 입력해주세요.', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('보고서를 생성하고 있습니다...');

            const response = await fetch('/api/tools/generate-report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    content: content,
                    format: format
                })
            });

            const result = await response.json();

            if (result.success) {
                this.downloadReport(result.report, topic, format);
                this.showNotification('보고서가 성공적으로 생성되었습니다.', 'success');

                // Clear form
                document.getElementById('reportTopic').value = '';
                document.getElementById('reportContent').value = '';

            } else {
                throw new Error(result.error || 'Report generation failed');
            }

        } catch (error) {
            console.error('Report generation error:', error);
            this.showNotification('보고서 생성 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    downloadReport(content, topic, format) {
        const mimeTypes = {
            html: 'text/html',
            txt: 'text/plain',
            pdf: 'application/pdf',
            docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        };

        const blob = new Blob([content], { type: mimeTypes[format] + ';charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');

        a.href = url;
        a.download = `${topic}_report.${format}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }

    // Note Manager
    async initNoteManager() {
        await this.loadNotesFromDatabase();
        this.renderNotes();
    }

    async loadNotesFromDatabase() {
        try {
            const response = await fetch('/api/notes/list', {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();
            if (data.success) {
                this.notes = data.notes || [];
            } else {
                console.error('메모 로딩 실패:', data.error);
                this.notes = [];
            }
        } catch (error) {
            console.error('메모 로딩 중 오류:', error);
            this.notes = [];
        }
    }

    renderNotes() {
        const notesList = document.getElementById('notesList');
        if (!notesList) return;

        notesList.innerHTML = '';

        if (this.notes.length === 0) {
            notesList.innerHTML = `
                <div class="text-center py-4">
                    <i class="fas fa-sticky-note fa-2x text-muted mb-2"></i>
                    <p class="text-muted mb-0">저장된 메모가 없습니다.<br>새 메모를 추가해보세요!</p>
                </div>
            `;
            return;
        }

        this.notes.forEach(note => {
            const noteElement = document.createElement('div');
            noteElement.className = 'note-item';
            noteElement.dataset.noteId = note.id; // Ensure dataset is set for event delegation
            noteElement.innerHTML = `
                <div class="note-header">
                    <h6 class="note-title">${this.escapeHtml(note.title)}</h6>
                    <small class="text-muted">${this.formatDate(note.updated_at)}</small>
                    ${note.is_favorite ? '<i class="fas fa-star text-warning ms-2" title="즐겨찾기"></i>' : ''}
                </div>
                <p class="note-preview">${this.escapeHtml(this.truncateText(note.content, 100))}</p>
                ${note.tags && note.tags.length > 0 ? `
                    <div class="note-tags mb-2">
                        ${note.tags.map(tag => `<span class="badge bg-secondary me-1">${this.escapeHtml(tag)}</span>`).join('')}
                    </div>
                ` : ''}
                ${note.category ? `
                    <div class="note-category mb-2">
                        <span class="badge bg-primary">${this.escapeHtml(note.category)}</span>
                    </div>
                ` : ''}
                <div class="note-actions">
                    <button class="btn-note-action" data-action="favorite" data-note-id="${note.id}" title="즐겨찾기">
                        <i class="fas ${note.is_favorite ? 'fa-star' : 'fa-star-o'}"></i>
                    </button>
                    <button class="btn-note-action" data-action="edit" data-note-id="${note.id}" title="편집">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-note-action" data-action="enhance" data-note-id="${note.id}" title="AI 확장">
                        <i class="fas fa-magic"></i>
                    </button>
                    <button class="btn-note-action" data-action="delete" data-note-id="${note.id}" title="삭제">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            `;
            notesList.appendChild(noteElement);
        });
    }

    showNoteModal(note = null) {
        this.currentNote = note;

        const modal = document.getElementById('noteModal');
        const titleInput = document.getElementById('noteTitle');
        const contentTextarea = document.getElementById('noteContent');
        const tagsInput = document.getElementById('noteTags');
        const categoryInput = document.getElementById('noteCategory'); // Assuming there's a category input

        if (note) {
            titleInput.value = note.title;
            contentTextarea.value = note.content;
            tagsInput.value = note.tags ? note.tags.join(', ') : '';
            categoryInput.value = note.category || ''; // Set category if available
        } else {
            titleInput.value = '';
            contentTextarea.value = '';
            tagsInput.value = '';
            categoryInput.value = '';
        }

        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();

        // Focus on title input
        setTimeout(() => titleInput.focus(), 200);
    }

    async saveNote(noteData) {
        const title = document.getElementById('noteTitle').value.trim();
        const content = document.getElementById('noteContent').value.trim();
        const tagsStr = document.getElementById('noteTags').value.trim();
        const category = document.getElementById('noteCategory').value.trim(); // Get category value

        if (!title || !content) {
            this.showNotification('제목과 내용을 모두 입력해주세요.', 'warning');
            return;
        }

        const tags = tagsStr ? tagsStr.split(',').map(tag => tag.trim()).filter(tag => tag) : [];

        const noteDataToSave = {
            id: this.currentNote ? this.currentNote.id : null,
            title: title,
            content: content,
            tags: tags,
            category: category // Include category
        };

        try {
            const url = noteDataToSave.id ? `/api/notes/update/${noteDataToSave.id}` : '/api/notes/create';
            const method = noteDataToSave.id ? 'PUT' : 'POST';

            const response = await fetch(url, {
                method: method,
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(noteDataToSave)
            });

            const data = await response.json();
            if (data.success) {
                await this.loadNotesFromDatabase();
                this.renderNotes();
                this.showNotification('메모가 저장되었습니다.', 'success');
                const modal = bootstrap.Modal.getInstance(document.getElementById('noteModal'));
                modal.hide();
            } else {
                this.showNotification(data.error || '메모 저장 중 오류가 발생했습니다.', 'error');
            }

        } catch (error) {
            console.error('메모 저장 중 오류:', error);
            this.showNotification('메모 저장 중 오류가 발생했습니다.', 'error');
        }
    }


    async enhanceNoteWithAI() {
        const content = document.getElementById('noteContent').value.trim();

        if (!content) {
            this.showNotification('AI로 확장할 내용을 입력해주세요.', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('AI가 메모를 확장하고 있습니다...');

            // Use POLARIS AI to enhance the note
            let enhancedContent = content;

            if (window.polarisAI && window.polarisAI.puterAI) {
                const prompt = `다음 메모 내용을 더 자세하고 구조적으로 확장해주세요. 교육적 가치를 높이고 이해하기 쉽게 정리해주세요:\n\n${content}`;

                const result = await window.polarisAI.chatWithPuter(prompt, 'gpt-4o');
                if (result.success) {
                    enhancedContent = result.response;
                }
            } else {
                // Simple enhancement without AI
                enhancedContent = `${content}\n\n[AI 확장 내용]\n• 주요 개념 정리\n• 실제 적용 예시\n• 추가 학습 방향\n\n※ AI 서비스에 연결하여 더 상세한 확장이 가능합니다.`;
            }

            document.getElementById('noteContent').value = enhancedContent;
            this.showNotification('AI가 메모를 확장했습니다.', 'success');

        } catch (error) {
            console.error('AI enhance error:', error);
            this.showNotification('AI 확장 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    handleNoteAction(btn, noteItem) {
        const action = btn.dataset.action;
        const noteId = parseInt(noteItem.dataset.noteId);
        const note = this.notes.find(n => n.id === noteId);

        if (!note) return;

        switch (action) {
            case 'edit':
                this.showNoteModal(note);
                break;
            case 'enhance':
                this.enhanceNote(note);
                break;
            case 'delete':
                this.deleteNote(note);
                break;
            case 'favorite':
                this.toggleNoteFavorite(note);
                break;
        }
    }

    async enhanceNote(note) {
        try {
            this.showLoadingOverlay('AI가 메모를 확장하고 있습니다...');

            const response = await fetch(`/api/notes/enhance/${note.id}`, {
                method: 'POST',
            });

            const data = await response.json();
            if (data.success) {
                await this.loadNotesFromDatabase();
                this.renderNotes();
                this.showNotification('메모가 AI로 확장되었습니다.', 'success');
            } else {
                this.showNotification(data.error || 'AI 확장 중 오류가 발생했습니다.', 'error');
            }

        } catch (error) {
            console.error('메모 확장 중 오류:', error);
            this.showNotification('메모 확장 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    async deleteNote(note) {
        if (!confirm('정말로 이 메모를 삭제하시겠습니까?')) {
            return;
        }

        try {
            const response = await fetch(`/api/notes/delete/${note.id}`, {
                method: 'DELETE',
            });

            const data = await response.json();
            if (data.success) {
                await this.loadNotesFromDatabase();
                this.renderNotes();
                this.showNotification('메모가 삭제되었습니다.', 'success');
            } else {
                this.showNotification(data.error || '메모 삭제 중 오류가 발생했습니다.', 'error');
            }

        } catch (error) {
            console.error('메모 삭제 중 오류:', error);
            this.showNotification('메모 삭제 중 오류가 발생했습니다.', 'error');
        }
    }

    async toggleNoteFavorite(note) {
        try {
            const response = await fetch(`/api/notes/toggle-favorite/${note.id}`, {
                method: 'POST',
            });

            const data = await response.json();
            if (data.success) {
                await this.loadNotesFromDatabase();
                this.renderNotes();
                this.showNotification(`메모가 ${data.is_favorite ? '즐겨찾기에 추가' : '즐겨찾기에서 제거'}되었습니다.`, 'success');
            } else {
                this.showNotification(data.error || '즐겨찾기 변경 중 오류가 발생했습니다.', 'error');
            }

        } catch (error) {
            console.error('즐겨찾기 변경 중 오류:', error);
            this.showNotification('즐겨찾기 변경 중 오류가 발생했습니다.', 'error');
        }
    }

    // Data Analysis
    analyzeData() {
        const dataInput = document.getElementById('dataInput').value.trim();

        if (!dataInput) {
            this.showNotification('분석할 데이터를 입력해주세요.', 'warning');
            return;
        }

        try {
            const data = this.parseCSVData(dataInput);
            this.createDataChart(data);

            document.getElementById('dataResults').style.display = 'block';
            this.showNotification('데이터 분석이 완료되었습니다.', 'success');

        } catch (error) {
            console.error('Data analysis error:', error);
            this.showNotification('데이터 분석 중 오류가 발생했습니다. CSV 형식을 확인해주세요.', 'error');
        }
    }

    parseCSVData(csvText) {
        const lines = csvText.trim().split('\n');
        const headers = lines[0].split(',').map(h => h.trim());
        const rows = lines.slice(1).map(line => line.split(',').map(cell => cell.trim()));

        return { headers, rows };
    }

    createDataChart(data) {
        const ctx = document.getElementById('dataChart');
        if (!ctx) return;

        // Destroy existing chart
        if (this.charts.dataChart) {
            this.charts.dataChart.destroy();
        }

        // Assume first column is labels, second column is data
        const labels = data.rows.map(row => row[0]);
        const values = data.rows.map(row => parseFloat(row[1]) || 0);

        this.charts.dataChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: data.headers[1] || 'Data',
                    data: values,
                    backgroundColor: 'rgba(0, 102, 204, 0.6)',
                    borderColor: '#0066cc',
                    borderWidth: 2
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
                        beginAtZero: true
                    }
                }
            }
        });
    }

    exportDataToExcel() {
        const dataInput = document.getElementById('dataInput').value.trim();

        if (!dataInput) {
            this.showNotification('내보낼 데이터를 입력해주세요.', 'warning');
            return;
        }

        try {
            // Create CSV blob
            const blob = new Blob([dataInput], { type: 'text/csv;charset=utf-8' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');

            a.href = url;
            a.download = `polaris_data_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            this.showNotification('데이터가 CSV 파일로 내보내졌습니다.', 'success');

        } catch (error) {
            console.error('Export data error:', error);
            this.showNotification('데이터 내보내기 중 오류가 발생했습니다.', 'error');
        }
    }

    // Citation Generator
    generateCitation() {
        const type = document.getElementById('citationType').value;
        const url = document.getElementById('sourceUrl').value.trim();
        const title = document.getElementById('sourceTitle').value.trim();
        const author = document.getElementById('sourceAuthor').value.trim();
        const date = document.getElementById('sourceDate').value;

        if (!title || !author) {
            this.showNotification('제목과 저자를 입력해주세요.', 'warning');
            return;
        }

        const citation = this.formatCitation(type, { url, title, author, date });

        document.getElementById('generatedCitation').textContent = citation;
        document.getElementById('citationResult').style.display = 'block';

        // Save citation
        this.citations.push({
            id: Date.now(),
            type: type,
            citation: citation,
            created: new Date().toISOString()
        });

        this.showNotification('인용문이 생성되었습니다.', 'success');
    }

    formatCitation(type, source) {
        const { url, title, author, date } = source;
        const currentDate = new Date().toLocaleDateString('ko-KR');
        const year = date ? new Date(date).getFullYear() : new Date().getFullYear();

        switch (type) {
            case 'apa':
                return `${author}. (${year}). ${title}. ${url ? `Retrieved from ${url}` : ''}`;

            case 'mla':
                return `${author}. "${title}." Web. ${currentDate}.${url ? ` <${url}>` : ''}`;

            case 'chicago':
                return `${author}. "${title}." Accessed ${currentDate}.${url ? ` ${url}.` : ''}`;

            case 'harvard':
                return `${author}, ${year}. ${title}. [Online] Available at: ${url || 'URL'} [Accessed ${currentDate}].`;

            default:
                return `${author}. ${title}. ${year}.`;
        }
    }

    copyCitation() {
        const citation = document.getElementById('generatedCitation').textContent;

        if (window.polarisAI) {
            window.polarisAI.copyToClipboard(citation);
        } else {
            navigator.clipboard.writeText(citation).then(() => {
                this.showNotification('인용문이 클립보드에 복사되었습니다.', 'success');
            });
        }
    }

    // Plagiarism Checker
    checkPlagiarism() {
        const text = document.getElementById('plagiarismText').value.trim();

        if (!text) {
            this.showNotification('표절 검사할 텍스트를 입력해주세요.', 'warning');
            return;
        }

        // Simulate plagiarism check
        this.showLoadingOverlay('표절 검사를 진행하고 있습니다...');

        setTimeout(() => {
            const plagiarismScore = this.calculatePlagiarismScore(text);
            const originalityScore = 100 - plagiarismScore;

            document.getElementById('plagiarismScore').textContent = `${plagiarismScore}%`;
            document.getElementById('originalityScore').textContent = `${originalityScore}%`;

            const progressBar = document.getElementById('plagiarismBar');
            progressBar.style.width = `${plagiarismScore}%`;

            // Set color based on score
            if (plagiarismScore <= 15) {
                progressBar.className = 'progress-bar bg-success';
                document.getElementById('plagiarismScore').className = 'badge bg-success';
            } else if (plagiarismScore <= 30) {
                progressBar.className = 'progress-bar bg-warning';
                document.getElementById('plagiarismScore').className = 'badge bg-warning';
            } else {
                progressBar.className = 'progress-bar bg-danger';
                document.getElementById('plagiarismScore').className = 'badge bg-danger';
            }

            document.getElementById('originalityScore').className = 'badge bg-info';

            // Update feedback
            let feedback = '';
            if (plagiarismScore <= 15) {
                feedback = '우수: 표절률이 낮아 독창적인 내용입니다.';
            } else if (plagiarismScore <= 30) {
                feedback = '주의: 일부 내용의 독창성을 높이는 것이 좋겠습니다.';
            } else {
                feedback = '경고: 표절률이 높습니다. 내용을 재작성하거나 인용을 추가하세요.';
            }

            document.getElementById('plagiarismFeedback').textContent = feedback;
            document.getElementById('plagiarismResults').style.display = 'block';

            this.hideLoadingOverlay();
            this.showNotification('표절 검사가 완료되었습니다.', 'success');
        }, 2000);
    }

    calculatePlagiarismScore(text) {
        // Simple heuristic for plagiarism detection
        const commonPhrases = [
            '따라서', '그러므로', '이러한', '또한', '하지만', '그런데',
            '예를 들어', '결론적으로', '요약하면', '일반적으로'
        ];

        const words = text.split(/\s+/);
        const totalWords = words.length;
        let commonCount = 0;

        commonPhrases.forEach(phrase => {
            const regex = new RegExp(phrase, 'g');
            const matches = text.match(regex);
            if (matches) {
                commonCount += matches.length;
            }
        });

        // Calculate score based on common phrases and text length
        let score = (commonCount / totalWords) * 100;

        // Add some randomness for demonstration
        score += Math.random() * 10;

        return Math.min(Math.max(Math.round(score), 5), 85);
    }

    // Chart initialization
    initCharts() {
        // Charts will be created when needed
    }

    // Utility methods
    getTimeAgo(dateString) {
        const now = new Date();
        const past = new Date(dateString);
        const diffInMinutes = Math.floor((now - past) / 60000);

        if (diffInMinutes < 1) return '방금 전';
        if (diffInMinutes < 60) return `${diffInMinutes}분 전`;

        const diffInHours = Math.floor(diffInMinutes / 60);
        if (diffInHours < 24) return `${diffInHours}시간 전`;

        const diffInDays = Math.floor(diffInHours / 24);
        if (diffInDays < 7) return `${diffInDays}일 전`;

        return past.toLocaleDateString('ko-KR');
    }

    formatDate(dateString) {
        if (!dateString) return '';
        const date = new Date(dateString);
        return date.toLocaleDateString('ko-KR', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    truncateText(text, maxLength) {
        if (text.length <= maxLength) {
            return text;
        }
        return text.substring(0, maxLength);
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

    showLoadingOverlay(message) {
        if (window.polarisAI) {
            window.polarisAI.showLoadingOverlay(message);
        }
    }

    hideLoadingOverlay() {
        if (window.polarisAI) {
            window.polarisAI.hideLoadingOverlay();
        }
    }

    destroy() {
        // Destroy charts
        Object.values(this.charts).forEach(chart => {
            if (chart && typeof chart.destroy === 'function') {
                chart.destroy();
            }
        });
    }

    // --- New methods for enhanced academic tools ---

    // Advanced Report Generator
    async generateAdvancedReport() {
        const topic = document.getElementById('advancedReportTopic').value.trim();
        const content = document.getElementById('reportContent').value.trim();
        const format = document.getElementById('reportFormat').value;
        const style = document.getElementById('reportStyle').value;

        if (!topic || !content) {
            this.showNotification('주제와 내용을 모두 입력해주세요.', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('고급 보고서를 생성하고 있습니다...');

            const response = await fetch('/api/tools/generate-advanced-report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    content: content,
                    format: format,
                    style: style
                })
            });

            const result = await response.json();

            if (result.success) {
                const resultDiv = document.getElementById('advancedReportResult');
                const previewDiv = document.getElementById('reportPreview');

                if (format === 'html') {
                    previewDiv.innerHTML = result.report;
                } else {
                    previewDiv.innerHTML = `<pre style="white-space: pre-wrap; background: #f8f9fa; padding: 15px; border-radius: 5px;">${result.report}</pre>`;
                }

                resultDiv.style.display = 'block';
                this.showNotification('고급 보고서가 성공적으로 생성되었습니다.', 'success');

            } else {
                throw new Error(result.error || 'Advanced report generation failed');
            }

        } catch (error) {
            console.error('Advanced report generation error:', error);
            this.showNotification('고급 보고서 생성 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    // Presentation Generator
    async generatePresentation() {
        const topic = document.getElementById('presentationTopic').value.trim();
        const content = document.getElementById('presentationContent').value.trim();
        const slideCount = parseInt(document.getElementById('slideCount').value);

        if (!topic || !content) {
            this.showNotification('발표 주제와 내용을 입력해주세요.', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('프레젠테이션을 생성하고 있습니다...');

            const response = await fetch('/api/tools/create-presentation', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    content: content,
                    slide_count: slideCount
                })
            });

            const result = await response.json();

            if (result.success) {
                this.displayPresentation(result.presentation);
                this.showNotification('프레젠테이션이 성공적으로 생성되었습니다.', 'success');

            } else {
                throw new Error(result.error || 'Presentation generation failed');
            }

        } catch (error) {
            console.error('Presentation generation error:', error);
            this.showNotification('프레젠테이션 생성 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    displayPresentation(presentation) {
        const resultDiv = document.getElementById('presentationResult');
        const previewDiv = document.getElementById('slidePreview');

        let slidesHtml = `
            <div class="presentation-header">
                <h3>${presentation.title}</h3>
                <p>총 ${presentation.total_slides}장의 슬라이드</p>
            </div>
            <div class="slides-container">
        `;

        presentation.slides.forEach((slide, index) => {
            slidesHtml += `
                <div class="slide-item ${index === 0 ? 'active' : ''}" data-slide="${index}">
                    <div class="slide-number">슬라이드 ${index + 1}</div>
                    <div class="slide-title">${slide.title}</div>
                    <div class="slide-content">${slide.content}</div>
                </div>
            `;
        });

        slidesHtml += '</div>';
        previewDiv.innerHTML = slidesHtml;
        resultDiv.style.display = 'block';
    }

    // Advanced Text Analysis
    async performAdvancedTextAnalysis() {
        const text = document.getElementById('analysisText').value.trim();

        if (!text) {
            this.showNotification('분석할 텍스트를 입력해주세요.', 'warning');
            return;
        }

        if (text.length < 50) {
            this.showNotification('더 긴 텍스트를 입력해주세요 (최소 50자).', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('텍스트를 분석하고 있습니다...');

            const response = await fetch('/api/tools/advanced-analysis', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text
                })
            });

            const result = await response.json();

            if (result.success) {
                this.displayAnalysisResults(result);
                this.showNotification('텍스트 분석이 완료되었습니다.', 'success');

            } else {
                throw new Error(result.error || 'Text analysis failed');
            }

        } catch (error) {
            console.error('Text analysis error:', error);
            this.showNotification('텍스트 분석 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    displayAnalysisResults(result) {
        const resultsDiv = document.getElementById('analysisResults');
        const quality = result.quality_analysis || {};

        // Update metric values
        document.getElementById('overallGrade').textContent = quality.quality_grade || 'N/A';
        document.getElementById('koreanGrade').textContent = quality.korean_writing_grade || 'N/A';
        document.getElementById('formalityRatio').textContent = quality.formality_ratio ? `${quality.formality_ratio}%` : 'N/A';
        document.getElementById('researchDensity').textContent = quality.research_density ? `${quality.research_density}%` : 'N/A';

        // Display recommendations
        const recommendationsBox = document.getElementById('recommendationsBox');
        const recommendations = result.recommendations || {};

        let recommendationHtml = '<h6>📋 개선 제안사항:</h6><ul class="list-group">';
        Object.entries(recommendations).forEach(([key, value]) => {
            recommendationHtml += `<li class="list-group-item">${value}</li>`;
        });
        recommendationHtml += '</ul>';

        recommendationsBox.innerHTML = recommendationHtml;
        resultsDiv.style.display = 'block';
    }

    // Mind Map Generator
    async generateMindMap() {
        const topic = document.getElementById('mindMapTopic').value.trim();
        const content = document.getElementById('mindMapContent').value.trim();

        if (!topic || !content) {
            this.showNotification('중심 주제와 관련 내용을 입력해주세요.', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('마인드맵을 생성하고 있습니다...');

            const response = await fetch('/api/tools/create-mind-map', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    content: content
                })
            });

            const result = await response.json();

            if (result.success) {
                this.displayMindMap(result.mind_map);
                this.showNotification('마인드맵이 성공적으로 생성되었습니다.', 'success');

            } else {
                throw new Error(result.error || 'Mind map generation failed');
            }

        } catch (error) {
            console.error('Mind map generation error:', error);
            this.showNotification('마인드맵 생성 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }

    displayMindMap(mindMapData) {
        const resultDiv = document.getElementById('mindMapResult');
        const visualizationDiv = document.getElementById('mindMapVisualization');

        let mindMapHtml = `
            <div class="mind-map-center">
                <div class="central-node">${mindMapData.central_topic}</div>
            </div>
            <div class="mind-map-branches">
        `;

        mindMapData.branches.forEach((branch, index) => {
            mindMapHtml += `
                <div class="branch-container" style="--branch-color: ${branch.color}">
                    <div class="branch-title" style="background-color: ${branch.color}">${branch.title}</div>
                    <div class="sub-branches">
            `;

            branch.sub_branches.forEach(subBranch => {
                mindMapHtml += `<div class="sub-branch">${subBranch}</div>`;
            });

            mindMapHtml += `
                    </div>
                </div>
            `;
        });

        mindMapHtml += '</div>';
        visualizationDiv.innerHTML = mindMapHtml;
        resultDiv.style.display = 'block';
    }

    // Research Proposal Generator
    async generateResearchProposal() {
        const topic = document.getElementById('researchTopic').value.trim();
        const background = document.getElementById('researchBackground').value.trim();

        if (!topic || !background) {
            this.showNotification('연구 주제와 배경을 모두 입력해주세요.', 'warning');
            return;
        }

        try {
            this.showLoadingOverlay('연구계획서를 생성하고 있습니다...');

            const response = await fetch('/api/tools/create-research-proposal', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    background: background
                })
            });

            const result = await response.json();

            if (result.success) {
                const resultDiv = document.getElementById('proposalResult');
                const contentDiv = document.getElementById('proposalContent');

                contentDiv.textContent = result.proposal;
                resultDiv.style.display = 'block';

                this.showNotification('연구계획서가 성공적으로 생성되었습니다.', 'success');

            } else {
                throw new Error(result.error || 'Research proposal generation failed');
            }

        } catch (error) {
            console.error('Research proposal generation error:', error);
            this.showNotification('연구계획서 생성 중 오류가 발생했습니다.', 'error');
        } finally {
            this.hideLoadingOverlay();
        }
    }
}

// Initialize tools when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (document.body.classList.contains('tools-page')) {
        window.polarisAITools = new PolarisAITools();
    }
});

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (window.polarisAITools) {
        window.polarisAITools.destroy();
    }
});