from flask import render_template, request, redirect, url_for, flash, jsonify, session, send_file
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime
import json
import os

from app import app, db
from models import User, ChatSession, ChatMessage, ActivityLog, Document, ResearchData, Note
from ai_service import AIService
from academic_tools import AcademicTools
from web_scraper import get_website_text_content
from enhanced_features import AdvancedAnalytics, SmartRecommendations, ContentValidator, SessionManager, ExportManager

ai_service = AIService()
academic_tools = AcademicTools()
advanced_analytics = AdvancedAnalytics()
smart_recommendations = SmartRecommendations()
content_validator = ContentValidator()
session_manager = SessionManager()
export_manager = ExportManager()

def log_activity(action, details=None):
    if current_user.is_authenticated:
        log = ActivityLog(
            user_id=current_user.id,
            action=action,
            details=details,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent'),
            session_id=session.get('session_id', '')
        )
        db.session.add(log)
        db.session.commit()

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('chat'))
    return render_template('index.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password', '')
        full_name = data.get('full_name', '')
        school = data.get('school', '')
        grade = data.get('grade', '')
        student_id = data.get('student_id', '')
        
        if User.query.filter_by(username=username).first():
            if request.is_json:
                return jsonify({'success': False, 'message': '이미 존재하는 사용자명입니다.'})
            flash('이미 존재하는 사용자명입니다.')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            if request.is_json:
                return jsonify({'success': False, 'message': '이미 등록된 이메일입니다.'})
            flash('이미 등록된 이메일입니다.')
            return redirect(url_for('register'))
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            full_name=full_name,
            school=school,
            grade=grade,
            student_id=student_id
        )
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        log_activity('회원가입', f'새 계정 생성: {username}')
        
        if request.is_json:
            return jsonify({'success': True, 'redirect': url_for('chat')})
        return redirect(url_for('chat'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        username = data.get('username', '')
        password = data.get('password', '')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            if not user.is_active:
                message = '계정이 비활성화되었습니다. 관리자에게 문의하세요.'
                if request.is_json:
                    return jsonify({'success': False, 'message': message})
                flash(message)
                return redirect(url_for('login'))
            
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            log_activity('로그인', f'사용자 로그인: {username}')
            
            if request.is_json:
                return jsonify({'success': True, 'redirect': url_for('chat')})
            return redirect(url_for('chat'))
        else:
            message = '잘못된 사용자명 또는 비밀번호입니다.'
            if request.is_json:
                return jsonify({'success': False, 'message': message})
            flash(message)
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    log_activity('로그아웃', f'사용자 로그아웃: {current_user.username}')
    logout_user()
    return redirect(url_for('index'))

@app.route('/chat')
@login_required
def chat():
    sessions = ChatSession.query.filter_by(user_id=current_user.id).order_by(ChatSession.updated_at.desc()).all()
    return render_template('chat.html', sessions=sessions)

@app.route('/api/chat/new', methods=['POST'])
@login_required
def new_chat():
    session = ChatSession(user_id=current_user.id)
    db.session.add(session)
    db.session.commit()
    
    log_activity('새 채팅 세션 생성', f'세션 ID: {session.id}')
    
    return jsonify({
        'success': True,
        'session_id': session.id,
        'title': session.title
    })

@app.route('/api/chat/<int:session_id>/messages')
@login_required
def get_messages(session_id):
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
    
    messages = []
    for msg in session.messages:
        messages.append({
            'id': msg.id,
            'role': msg.role,
            'content': msg.content,
            'model_used': msg.model_used,
            'reliability_score': msg.reliability_score,
            'plagiarism_score': msg.plagiarism_score,
            'created_at': msg.created_at.isoformat()
        })
    
    return jsonify({'messages': messages})

@app.route('/api/chat/save-message', methods=['POST'])
@login_required
def save_message():
    data = request.get_json()
    session_id = data.get('session_id')
    role = data.get('role')
    content = data.get('content')
    model_used = data.get('model_used')
    reliability_score = data.get('reliability_score')
    plagiarism_score = data.get('plagiarism_score')
    processing_time = data.get('processing_time')
    
    if not session_id or not role or not content:
        return jsonify({'error': '필수 필드가 누락되었습니다.'}), 400
    
    # Verify session ownership
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
    
    try:
        # Save message
        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            model_used=model_used,
            reliability_score=reliability_score,
            plagiarism_score=plagiarism_score,
            processing_time=processing_time
        )
        db.session.add(message)
        
        # Update session
        session.updated_at = datetime.utcnow()
        if session.title == '새 대화' and role == 'user':
            session.title = content[:50] + ('...' if len(content) > 50 else '')
        
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'메시지 저장 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/chat/send', methods=['POST'])
@login_required
def send_message():
    data = request.get_json()
    session_id = data.get('session_id')
    message = data.get('message')
    model = data.get('model', 'gpt-4o')
    
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
    
    try:
        # POLARIS AI 시스템 프롬프트 적용
        system_enhanced_message = f"""
🌟 **POLARIS AI**: 중일초등학교 6학년 보라반 전용 AI 도우미

너는 POLARIS AI야! 중일초등학교 6학년 보라반 학생들의 도우미 AI로서:
- 6학년 수준에 맞는 친근하고 재미있는 설명
- ChatGPT Pro 수준의 전문성과 정확성
- 연구 기반의 신뢰할 수 있는 정보
- 길고 자세한 답변으로 완전한 이해 지원
- 이모지와 아이콘을 활용한 시각적 설명
- 대화 내용을 기억하며 연속성 유지

사용자 질문: {message}
"""
        
        # Get AI response (only when using backend API directly)
        start_time = datetime.utcnow()
        response = ai_service.chat(system_enhanced_message, model)
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Calculate reliability and plagiarism scores
        reliability_score = ai_service.calculate_reliability(response)
        plagiarism_score = ai_service.check_plagiarism(response)
        
        # Save user message
        user_msg = ChatMessage(
            session_id=session_id,
            role='user',
            content=message
        )
        db.session.add(user_msg)
        
        # Save AI response
        ai_msg = ChatMessage(
            session_id=session_id,
            role='assistant',
            content=response,
            model_used=model,
            reliability_score=reliability_score,
            plagiarism_score=plagiarism_score,
            processing_time=processing_time
        )
        db.session.add(ai_msg)
        
        # Update session
        session.updated_at = datetime.utcnow()
        if session.title == '새 대화':
            session.title = message[:50] + ('...' if len(message) > 50 else '')
        
        db.session.commit()
        
        log_activity('AI 대화', f'모델: {model}, 세션: {session_id}')
        
        return jsonify({
            'success': True,
            'response': response,
            'model_used': model,
            'reliability_score': reliability_score,
            'plagiarism_score': plagiarism_score,
            'processing_time': processing_time
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'AI 응답 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/tools')
@login_required
def tools():
    return render_template('tools.html')

@app.route('/api/tools/scrape', methods=['POST'])
@login_required
def scrape_website():
    data = request.get_json()
    url = data.get('url')
    
    try:
        content = get_website_text_content(url)
        summary = ai_service.summarize(content)
        reliability = ai_service.assess_source_reliability(url, content)
        
        # Save research data
        research = ResearchData(
            user_id=current_user.id,
            query=data.get('query', ''),
            url=url,
            title=data.get('title', ''),
            content=content,
            summary=summary,
            source_reliability=reliability
        )
        db.session.add(research)
        db.session.commit()
        
        log_activity('웹 스크래핑', f'URL: {url}')
        
        return jsonify({
            'success': True,
            'content': content,
            'summary': summary,
            'reliability': reliability
        })
        
    except Exception as e:
        return jsonify({'error': f'웹 스크래핑 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/tools/generate-report', methods=['POST'])
@login_required
def generate_report():
    data = request.get_json()
    topic = data.get('topic')
    content = data.get('content')
    format_type = data.get('format', 'html')
    
    try:
        report = academic_tools.generate_report(topic, content, format_type)
        
        # Save document
        doc = Document(
            user_id=current_user.id,
            title=topic,
            content=report,
            file_type=format_type
        )
        db.session.add(doc)
        db.session.commit()
        
        log_activity('보고서 생성', f'제목: {topic}, 형식: {format_type}')
        
        return jsonify({
            'success': True,
            'report': report,
            'document_id': doc.id
        })
        
    except Exception as e:
        return jsonify({'error': f'보고서 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        flash('관리자 권한이 필요합니다.')
        return redirect(url_for('chat'))
    
    # Get statistics
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    total_sessions = ChatSession.query.count()
    total_messages = ChatMessage.query.count()
    
    recent_activities = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(50).all()
    
    return render_template('admin.html', 
                         total_users=total_users,
                         active_users=active_users,
                         total_sessions=total_sessions,
                         total_messages=total_messages,
                         recent_activities=recent_activities)

@app.route('/api/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    users = User.query.all()
    user_list = []
    
    for user in users:
        user_list.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'school': user.school,
            'grade': user.grade,
            'is_active': user.is_active,
            'is_admin': user.is_admin,
            'created_at': user.created_at.isoformat(),
            'last_login': user.last_login.isoformat() if user.last_login else None
        })
    
    return jsonify({'users': user_list})

@app.route('/api/admin/export-data')
@login_required
def export_data():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    try:
        from see_data import export_all_data
        file_path = export_all_data()
        return send_file(file_path, as_attachment=True, download_name='polaris_ai_data.xlsx')
    except Exception as e:
        return jsonify({'error': f'데이터 내보내기 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/admin/toggle-user/<int:user_id>', methods=['POST'])
@login_required
def toggle_user_status(user_id):
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    
    log_activity('사용자 상태 변경', f'사용자: {user.username}, 활성화: {user.is_active}')
    
    return jsonify({'success': True, 'is_active': user.is_active})

# Enhanced Admin Features
@app.route('/api/admin/promote-user/<int:user_id>', methods=['POST'])
@login_required
def promote_user(user_id):
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    user = User.query.get_or_404(user_id)
    user.is_admin = not user.is_admin
    db.session.commit()
    
    log_activity('관리자 권한 변경', f'사용자: {user.username}, 관리자: {user.is_admin}')
    
    return jsonify({'success': True, 'is_admin': user.is_admin})

@app.route('/api/admin/reset-user-password/<int:user_id>', methods=['POST'])
@login_required
def reset_user_password(user_id):
    """관리자가 사용자 비밀번호 재설정"""
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    user = User.query.get_or_404(user_id)
    new_password = 'polaris123!'  # 임시 비밀번호
    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    
    log_activity('비밀번호 재설정', f'관리자가 {user.username}의 비밀번호를 재설정')
    
    return jsonify({'success': True, 'new_password': new_password})

@app.route('/api/admin/system-maintenance', methods=['POST'])
@login_required
def system_maintenance():
    """시스템 유지보수 모드"""
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    data = request.get_json()
    action = data.get('action')
    
    if action == 'cleanup_old_sessions':
        # 30일 이상 된 세션 정리
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_sessions = ChatSession.query.filter(ChatSession.updated_at < cutoff_date).all()
        
        for session in old_sessions:
            db.session.delete(session)
        
        db.session.commit()
        log_activity('시스템 정리', f'{len(old_sessions)}개의 오래된 세션 삭제')
        
        return jsonify({'success': True, 'cleaned': len(old_sessions)})
    
    elif action == 'optimize_database':
        # 데이터베이스 최적화 (SQLite VACUUM)
        try:
            db.session.execute('VACUUM')
            db.session.commit()
            log_activity('데이터베이스 최적화', '데이터베이스 최적화 완료')
            return jsonify({'success': True, 'message': '데이터베이스 최적화 완료'})
        except Exception as e:
            return jsonify({'error': f'최적화 실패: {str(e)}'}), 500
    
    return jsonify({'error': '알 수 없는 작업입니다.'}), 400

@app.route('/api/admin/bulk-actions', methods=['POST'])
@login_required
def admin_bulk_actions():
    """대량 작업 처리"""
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    data = request.get_json()
    action = data.get('action')
    user_ids = data.get('user_ids', [])
    
    if action == 'deactivate_users':
        users = User.query.filter(User.id.in_(user_ids)).all()
        for user in users:
            if user.id != current_user.id:  # 자기 자신은 제외
                user.is_active = False
        db.session.commit()
        
        log_activity('대량 사용자 비활성화', f'{len(users)}명의 사용자 비활성화')
        return jsonify({'success': True, 'affected': len(users)})
    
    elif action == 'delete_users':
        count = 0
        for user_id in user_ids:
            if user_id != current_user.id:  # 자기 자신은 제외
                user = User.query.get(user_id)
                if user:
                    # 관련 데이터 모두 삭제
                    ChatSession.query.filter_by(user_id=user_id).delete()
                    ActivityLog.query.filter_by(user_id=user_id).delete()
                    Document.query.filter_by(user_id=user_id).delete()
                    ResearchData.query.filter_by(user_id=user_id).delete()
                    Note.query.filter_by(user_id=user_id).delete()
                    db.session.delete(user)
                    count += 1
        
        db.session.commit()
        log_activity('대량 사용자 삭제', f'{count}명의 사용자 완전 삭제')
        return jsonify({'success': True, 'deleted': count})
    
    return jsonify({'error': '알 수 없는 작업입니다.'}), 400

@app.route('/api/admin/delete-user/<int:user_id>', methods=['DELETE'])
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    if user_id == current_user.id:
        return jsonify({'error': '자기 자신은 삭제할 수 없습니다.'}), 400
    
    user = User.query.get_or_404(user_id)
    
    # Delete related data
    ChatSession.query.filter_by(user_id=user_id).delete()
    ActivityLog.query.filter_by(user_id=user_id).delete()
    Document.query.filter_by(user_id=user_id).delete()
    ResearchData.query.filter_by(user_id=user_id).delete()
    
    db.session.delete(user)
    db.session.commit()
    
    log_activity('사용자 삭제', f'삭제된 사용자: {user.username}')
    
    return jsonify({'success': True})

@app.route('/api/admin/stats')
@login_required
def admin_stats():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    from datetime import datetime, timedelta
    from sqlalchemy import func
    
    # Basic stats
    total_users = User.query.count()
    active_users = User.query.filter_by(active=True).count()
    admin_users = User.query.filter_by(is_admin=True).count()
    total_sessions = ChatSession.query.count()
    total_messages = ChatMessage.query.count()
    total_documents = Document.query.count()
    total_research = ResearchData.query.count()
    
    # Recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_users = User.query.filter(User.created_at >= week_ago).count()
    recent_sessions = ChatSession.query.filter(ChatSession.created_at >= week_ago).count()
    recent_messages = ChatMessage.query.filter(ChatMessage.created_at >= week_ago).count()
    
    # Model usage statistics
    model_stats = db.session.query(
        ChatMessage.model_used,
        func.count(ChatMessage.id).label('count')
    ).filter(
        ChatMessage.model_used.isnot(None)
    ).group_by(ChatMessage.model_used).all()
    
    # Average reliability and plagiarism scores
    avg_reliability = db.session.query(func.avg(ChatMessage.reliability_score)).scalar() or 0
    avg_plagiarism = db.session.query(func.avg(ChatMessage.plagiarism_score)).scalar() or 0
    
    return jsonify({
        'basic_stats': {
            'total_users': total_users,
            'active_users': active_users,
            'admin_users': admin_users,
            'total_sessions': total_sessions,
            'total_messages': total_messages,
            'total_documents': total_documents,
            'total_research': total_research
        },
        'recent_activity': {
            'new_users_week': recent_users,
            'new_sessions_week': recent_sessions,
            'new_messages_week': recent_messages
        },
        'model_usage': [{'model': model, 'count': count} for model, count in model_stats],
        'quality_metrics': {
            'avg_reliability': round(avg_reliability, 3),
            'avg_plagiarism': round(avg_plagiarism, 3)
        }
    })

# 관리자 전용 채팅 기록 조회
@app.route('/api/admin/all-chat-sessions')
@login_required
def admin_get_all_chat_sessions():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        user_filter = request.args.get('user', '')
        
        # 기본 쿼리
        query = db.session.query(ChatSession, User).join(User, ChatSession.user_id == User.id)
        
        # 사용자 필터 적용
        if user_filter:
            query = query.filter(User.username.contains(user_filter))
        
        # 페이징 적용
        sessions_paginated = query.order_by(ChatSession.updated_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        sessions_data = []
        for session, user in sessions_paginated.items:
            message_count = ChatMessage.query.filter_by(session_id=session.id).count()
            last_message = ChatMessage.query.filter_by(session_id=session.id).order_by(ChatMessage.created_at.desc()).first()
            
            sessions_data.append({
                'id': session.id,
                'title': session.title,
                'user_id': user.id,
                'username': user.username,
                'user_email': user.email,
                'message_count': message_count,
                'created_at': session.created_at.isoformat(),
                'updated_at': session.updated_at.isoformat(),
                'last_message_preview': last_message.content[:100] + '...' if last_message and len(last_message.content) > 100 else last_message.content if last_message else None,
                'last_message_time': last_message.created_at.isoformat() if last_message else None
            })
        
        return jsonify({
            'success': True,
            'sessions': sessions_data,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': sessions_paginated.total,
                'pages': sessions_paginated.pages,
                'has_prev': sessions_paginated.has_prev,
                'has_next': sessions_paginated.has_next
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'채팅 세션 조회 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/admin/chat-session/<int:session_id>/messages')
@login_required
def admin_get_session_messages(session_id):
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    try:
        # 세션 존재 확인 및 사용자 정보 가져오기
        session = db.session.query(ChatSession, User).join(User, ChatSession.user_id == User.id).filter(ChatSession.id == session_id).first()
        
        if not session:
            return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
        
        chat_session, user = session
        
        # 메시지 조회
        messages = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).all()
        
        messages_data = []
        for msg in messages:
            messages_data.append({
                'id': msg.id,
                'role': msg.role,
                'content': msg.content,
                'model_used': msg.model_used,
                'reliability_score': msg.reliability_score,
                'plagiarism_score': msg.plagiarism_score,
                'processing_time': msg.processing_time,
                'created_at': msg.created_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'session_info': {
                'id': chat_session.id,
                'title': chat_session.title,
                'user_id': user.id,
                'username': user.username,
                'user_email': user.email,
                'created_at': chat_session.created_at.isoformat(),
                'updated_at': chat_session.updated_at.isoformat()
            },
            'messages': messages_data
        })
        
    except Exception as e:
        return jsonify({'error': f'메시지 조회 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/admin/backup-database')
@login_required
def admin_backup_database():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    try:
        from see_data import export_all_data
        
        # 백업 파일 생성
        backup_file_path = export_all_data()
        
        if backup_file_path and os.path.exists(backup_file_path):
            log_activity('전체 데이터베이스 백업', f'백업 파일: {backup_file_path}')
            
            # 파일 다운로드 제공
            return send_file(
                backup_file_path, 
                as_attachment=True, 
                download_name=f'polaris_ai_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
        else:
            return jsonify({'error': '백업 파일 생성에 실패했습니다.'}), 500
            
    except Exception as e:
        return jsonify({'error': f'데이터베이스 백업 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/admin/system-health')
@login_required
def system_health():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    import psutil
    import os
    
    # System metrics
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Database connection test
    try:
        db.session.execute('SELECT 1')
        db_status = 'healthy'
    except Exception as e:
        db_status = f'error: {str(e)}'
    
    return jsonify({
        'system_metrics': {
            'cpu_usage': cpu_percent,
            'memory_usage': memory.percent,
            'memory_available': memory.available // (1024**2),  # MB
            'disk_usage': disk.percent,
            'disk_free': disk.free // (1024**3),  # GB
        },
        'database_status': db_status,
        'environment': {
            'python_version': os.sys.version,
            'platform': os.name
        }
    })

# Advanced Chat Features
@app.route('/api/chat/sessions')
@login_required
def get_chat_sessions():
    sessions = ChatSession.query.filter_by(user_id=current_user.id).order_by(ChatSession.updated_at.desc()).all()
    session_list = []
    
    for session in sessions:
        message_count = len(session.messages)
        last_message = session.messages[-1] if session.messages else None
        
        session_list.append({
            'id': session.id,
            'title': session.title,
            'message_count': message_count,
            'created_at': session.created_at.isoformat(),
            'updated_at': session.updated_at.isoformat(),
            'last_message_preview': last_message.content[:100] + '...' if last_message and len(last_message.content) > 100 else last_message.content if last_message else None
        })
    
    return jsonify({'sessions': session_list})

@app.route('/api/chat/delete/<int:session_id>', methods=['DELETE'])
@login_required
def delete_chat_session(session_id):
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
    
    # Messages will be deleted automatically due to cascade
    db.session.delete(session)
    db.session.commit()
    
    log_activity('채팅 세션 삭제', f'세션 ID: {session_id}')
    
    return jsonify({'success': True})

@app.route('/api/chat/rename/<int:session_id>', methods=['PUT'])
@login_required
def rename_chat_session(session_id):
    data = request.get_json()
    new_title = data.get('title', '').strip()
    
    if not new_title:
        return jsonify({'error': '제목을 입력해주세요.'}), 400
    
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
    
    session.title = new_title
    session.updated_at = datetime.utcnow()
    db.session.commit()
    
    log_activity('채팅 세션 이름 변경', f'세션 ID: {session_id}, 새 제목: {new_title}')
    
    return jsonify({'success': True, 'title': new_title})

# Enhanced Academic Tools
@app.route('/api/tools/analyze-text', methods=['POST'])
@login_required
def analyze_text():
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': '분석할 텍스트를 입력해주세요.'}), 400
    
    try:
        # Use academic tools for analysis
        analysis = academic_tools.analyze_writing_quality(text)
        
        # AI-powered analysis
        reliability_score = ai_service.calculate_reliability(text)
        plagiarism_score = ai_service.check_plagiarism(text)
        summary = ai_service.summarize(text)
        
        log_activity('텍스트 분석', f'분석된 텍스트 길이: {len(text)}자')
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'reliability_score': reliability_score,
            'plagiarism_score': plagiarism_score,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'error': f'텍스트 분석 중 오류가 발생했습니다: {str(e)}'}), 500

# AI Model selection endpoint
@app.route('/api/ai/models')
@login_required
def get_available_models():
    return jsonify({
        'models': [
            {'id': 'gpt-4o', 'name': 'GPT-4o', 'provider': 'OpenAI'},
            {'id': 'gpt-4.1', 'name': 'GPT-4.1', 'provider': 'OpenAI'},
            {'id': 'o1-mini', 'name': 'o1-mini', 'provider': 'OpenAI'},
            {'id': 'o3-mini', 'name': 'o3-mini', 'provider': 'OpenAI'},
            {'id': 'claude-3-sonnet', 'name': 'Claude 3 Sonnet', 'provider': 'Anthropic'},
            {'id': 'claude-sonnet-4', 'name': 'Claude Sonnet 4', 'provider': 'Anthropic'},
            {'id': 'grok-2', 'name': 'Grok-2', 'provider': 'xAI'},
            {'id': 'grok-3', 'name': 'Grok-3', 'provider': 'xAI'},
            {'id': 'grok-4', 'name': 'Grok-4', 'provider': 'xAI'}
        ]
    })

# Enhanced Analytics and Validation
@app.route('/api/tools/advanced-analysis', methods=['POST'])
@login_required
def advanced_text_analysis():
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': '분석할 텍스트를 입력해주세요.'}), 400
    
    try:
        from academic_tools import AcademicTools
        academic_tools = AcademicTools()
        
        # Enhanced writing quality analysis
        quality_analysis = academic_tools.analyze_writing_quality(text)
        
        log_activity('고급 텍스트 분석', f'분석된 텍스트 길이: {len(text)}자')
        
        return jsonify({
            'success': True,
            'quality_analysis': quality_analysis,
            'recommendations': {
                'formality': '더 격식있는 문체를 사용해보세요.' if quality_analysis.get('formality_ratio', 0) < 50 else '적절한 격식의 문체입니다.',
                'academic_style': '학술적 표현을 더 사용해보세요.' if quality_analysis.get('research_density', 0) < 5 else '학술적 표현이 적절합니다.',
                'readability': '문장 길이를 조절해보세요.' if quality_analysis.get('avg_sentence_length', 0) > 25 else '적절한 문장 길이입니다.'
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'고급 분석 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/tools/generate-advanced-report', methods=['POST'])
@login_required
def generate_advanced_report():
    """고급 보고서 생성"""
    data = request.get_json()
    topic = data.get('topic', '')
    content = data.get('content', '')
    format_type = data.get('format', 'html')
    style = data.get('style', 'academic')
    
    if not topic or not content:
        return jsonify({'error': '주제와 내용을 입력해주세요.'}), 400
    
    try:
        from academic_tools import AcademicTools
        academic_tools = AcademicTools()
        
        # Generate enhanced report
        report = academic_tools.generate_report(topic, content, format_type, style)
        
        # Save to database if needed
        document = Document(
            user_id=current_user.id,
            title=f"{topic} - 고급 보고서",
            content=report,
            file_type=format_type
        )
        db.session.add(document)
        db.session.commit()
        
        log_activity('고급 보고서 생성', f'주제: {topic}, 형식: {format_type}')
        
        return jsonify({
            'success': True,
            'report': report,
            'document_id': document.id,
            'format': format_type
        })
        
    except Exception as e:
        return jsonify({'error': f'고급 보고서 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/tools/create-presentation', methods=['POST'])
@login_required
def create_presentation():
    """프레젠테이션 생성"""
    data = request.get_json()
    topic = data.get('topic', '')
    content = data.get('content', '')
    slide_count = data.get('slide_count', 12)
    
    if not topic or not content:
        return jsonify({'error': '주제와 내용을 입력해주세요.'}), 400
    
    try:
        from academic_tools import AcademicTools
        academic_tools = AcademicTools()
        
        # Create advanced presentation
        presentation = academic_tools.create_advanced_presentation(topic, content, slide_count)
        
        log_activity('프레젠테이션 생성', f'주제: {topic}, 슬라이드 수: {len(presentation["slides"])}')
        
        return jsonify({
            'success': True,
            'presentation': presentation
        })
        
    except Exception as e:
        return jsonify({'error': f'프레젠테이션 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/tools/create-mind-map', methods=['POST'])
@login_required
def create_mind_map():
    """마인드맵 생성"""
    data = request.get_json()
    topic = data.get('topic', '')
    content = data.get('content', '')
    
    if not topic or not content:
        return jsonify({'error': '주제와 내용을 입력해주세요.'}), 400
    
    try:
        from academic_tools import AcademicTools
        academic_tools = AcademicTools()
        
        # Create mind map data
        mind_map = academic_tools.create_mind_map_data(topic, content)
        
        log_activity('마인드맵 생성', f'주제: {topic}')
        
        return jsonify({
            'success': True,
            'mind_map': mind_map
        })
        
    except Exception as e:
        return jsonify({'error': f'마인드맵 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/tools/create-research-proposal', methods=['POST'])
@login_required
def create_research_proposal():
    """연구계획서 생성"""
    data = request.get_json()
    topic = data.get('topic', '')
    background = data.get('background', '')
    
    if not topic or not background:
        return jsonify({'error': '연구 주제와 배경을 입력해주세요.'}), 400
    
    try:
        from academic_tools import AcademicTools
        academic_tools = AcademicTools()
        
        # Create research proposal
        proposal = academic_tools.create_research_proposal(topic, background)
        
        # Save to database
        document = Document(
            user_id=current_user.id,
            title=f"{topic} - 연구계획서",
            content=proposal,
            file_type='markdown'
        )
        db.session.add(document)
        db.session.commit()
        
        log_activity('연구계획서 생성', f'주제: {topic}')
        
        return jsonify({
            'success': True,
            'proposal': proposal,
            'document_id': document.id
        })
        
    except Exception as e:
        return jsonify({'error': f'연구계획서 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/export/chat-history/<int:session_id>', methods=['GET'])
@login_required
def export_chat_history(session_id):
    format_type = request.args.get('format', 'csv')
    
    # Verify session ownership
    session = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first()
    if not session:
        return jsonify({'error': '세션을 찾을 수 없습니다.'}), 404
    
    try:
        # Prepare message data
        messages = []
        for msg in session.messages:
            messages.append({
                'created_at': msg.created_at.isoformat(),
                'role': msg.role,
                'content': msg.content,
                'model_used': msg.model_used,
                'reliability_score': getattr(msg, 'reliability_score', None),
                'plagiarism_score': getattr(msg, 'plagiarism_score', None)
            })
        
        # Export in requested format
        exported_data = export_manager.export_chat_history(messages, format_type)
        
        log_activity('채팅 히스토리 내보내기', f'세션 ID: {session_id}, 형식: {format_type}')
        
        # Return appropriate response based on format
        if format_type == 'json':
            return jsonify({'success': True, 'data': exported_data})
        else:
            return jsonify({'success': True, 'data': exported_data, 'filename': f'chat_history_{session_id}.{format_type}'})
            
    except Exception as e:
        return jsonify({'error': f'내보내기 중 오류가 발생했습니다: {str(e)}'}), 500

# Research Data Management
@app.route('/api/research/save', methods=['POST'])
@login_required
def save_research():
    data = request.get_json()
    query = data.get('query', '')
    url = data.get('url', '')
    title = data.get('title', '')
    content = data.get('content', '')
    summary = data.get('summary', '')
    
    if not query:
        return jsonify({'error': '검색 쿼리를 입력해주세요.'}), 400
    
    try:
        # Calculate source reliability
        reliability = ai_service.assess_source_reliability(url, content) if url and content else 0.5
        
        research = ResearchData(
            user_id=current_user.id,
            query=query,
            url=url,
            title=title,
            content=content,
            summary=summary,
            source_reliability=reliability
        )
        
        db.session.add(research)
        db.session.commit()
        
        log_activity('연구 데이터 저장', f'쿼리: {query}')
        
        return jsonify({
            'success': True,
            'research_id': research.id,
            'reliability': reliability
        })
        
    except Exception as e:
        return jsonify({'error': f'연구 데이터 저장 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/research/list')
@login_required
def list_research():
    research_data = ResearchData.query.filter_by(user_id=current_user.id).order_by(ResearchData.created_at.desc()).all()
    
    research_list = []
    for research in research_data:
        research_list.append({
            'id': research.id,
            'query': research.query,
            'title': research.title,
            'url': research.url,
            'summary': research.summary[:200] + '...' if research.summary and len(research.summary) > 200 else research.summary,
            'source_reliability': research.source_reliability,
            'created_at': research.created_at.isoformat()
        })
    
    return jsonify({'research_data': research_list})

@app.route('/api/research/delete/<int:research_id>', methods=['DELETE'])
@login_required
def delete_research(research_id):
    research = ResearchData.query.filter_by(id=research_id, user_id=current_user.id).first()
    if not research:
        return jsonify({'error': '연구 데이터를 찾을 수 없습니다.'}), 404
    
    db.session.delete(research)
    db.session.commit()
    
    log_activity('연구 데이터 삭제', f'연구 ID: {research_id}')
    
    return jsonify({'success': True})

# Document Management
@app.route('/api/documents/list')
@login_required
def list_documents():
    documents = Document.query.filter_by(user_id=current_user.id).order_by(Document.updated_at.desc()).all()
    
    doc_list = []
    for doc in documents:
        doc_list.append({
            'id': doc.id,
            'title': doc.title,
            'file_type': doc.file_type,
            'content_preview': doc.content[:200] + '...' if doc.content and len(doc.content) > 200 else doc.content,
            'created_at': doc.created_at.isoformat(),
            'updated_at': doc.updated_at.isoformat()
        })
    
    return jsonify({'documents': doc_list})

@app.route('/api/documents/delete/<int:doc_id>', methods=['DELETE'])
@login_required
def delete_document(doc_id):
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first()
    if not document:
        return jsonify({'error': '문서를 찾을 수 없습니다.'}), 404
    
    # Remove file if exists
    if document.file_path and os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    db.session.delete(document)
    db.session.commit()
    
    log_activity('문서 삭제', f'문서 ID: {doc_id}')
    
    return jsonify({'success': True})

# User Settings and Preferences
@app.route('/api/user/profile', methods=['GET'])
@login_required
def get_user_profile():
    return jsonify({
        'user': {
            'id': current_user.id,
            'username': current_user.username,
            'email': current_user.email,
            'full_name': current_user.full_name,
            'school': current_user.school,
            'grade': current_user.grade,
            'student_id': current_user.student_id,
            'is_admin': current_user.is_admin,
            'created_at': current_user.created_at.isoformat(),
            'last_login': current_user.last_login.isoformat() if current_user.last_login else None
        }
    })

@app.route('/api/user/update-profile', methods=['PUT'])
@login_required
def update_user_profile():
    data = request.get_json()
    
    # Update allowed fields
    if 'full_name' in data:
        current_user.full_name = data['full_name']
    if 'school' in data:
        current_user.school = data['school']
    if 'grade' in data:
        current_user.grade = data['grade']
    if 'student_id' in data:
        current_user.student_id = data['student_id']
    
    db.session.commit()
    
    log_activity('프로필 업데이트', '사용자 정보 수정')
    
    return jsonify({'success': True, 'message': '프로필이 업데이트되었습니다.'})

# Session management with unique IDs
@app.before_request
def before_request():
    if current_user.is_authenticated:
        session.permanent = True
        if 'user_session_id' not in session:
            import uuid
            session['user_session_id'] = str(uuid.uuid4())

# Analytics Dashboard for Admins
@app.route('/api/admin/analytics')
@login_required
def admin_analytics():
    if not current_user.is_admin:
        return jsonify({'error': '권한이 없습니다.'}), 403
    
    try:
        from datetime import datetime, timedelta
        
        # Calculate date ranges
        today = datetime.utcnow().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        # User statistics
        total_users = User.query.count()
        active_users_week = User.query.filter(User.last_login >= week_ago).count()
        new_users_week = User.query.filter(User.created_at >= week_ago).count()
        
        # Activity statistics
        total_sessions = ChatSession.query.count()
        sessions_week = ChatSession.query.filter(ChatSession.created_at >= week_ago).count()
        total_messages = ChatMessage.query.count()
        messages_week = ChatMessage.query.filter(ChatMessage.created_at >= week_ago).count()
        
        # Document statistics
        total_documents = Document.query.count()
        documents_week = Document.query.filter(Document.created_at >= week_ago).count()
        
        # Research statistics
        total_research = ResearchData.query.count()
        research_week = ResearchData.query.filter(ResearchData.created_at >= week_ago).count()
        
        # Top users by activity
        top_users = db.session.query(
            User.username,
            db.func.count(ChatSession.id).label('session_count')
        ).join(ChatSession).group_by(User.id, User.username).order_by(
            db.func.count(ChatSession.id).desc()
        ).limit(10).all()
        
        return jsonify({
            'user_statistics': {
                'total_users': total_users,
                'active_users_week': active_users_week,
                'new_users_week': new_users_week
            },
            'activity_statistics': {
                'total_sessions': total_sessions,
                'sessions_week': sessions_week,
                'total_messages': total_messages,
                'messages_week': messages_week
            },
            'content_statistics': {
                'total_documents': total_documents,
                'documents_week': documents_week,
                'total_research': total_research,
                'research_week': research_week
            },
            'top_users': [{'username': user[0], 'session_count': user[1]} for user in top_users]
        })
        
    except Exception as e:
        return jsonify({'error': f'분석 데이터 생성 중 오류가 발생했습니다: {str(e)}'}), 500

# Note Management APIs
@app.route('/api/notes/list', methods=['GET'])
@login_required
def list_notes():
    """사용자의 메모 목록 조회"""
    try:
        notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.updated_at.desc()).all()
        notes_list = [note.to_dict() for note in notes]
        
        return jsonify({
            'success': True,
            'notes': notes_list
        })
        
    except Exception as e:
        return jsonify({'error': f'메모 목록 조회 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/notes/create', methods=['POST'])
@login_required
def create_note():
    """새 메모 생성"""
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        tags = data.get('tags', [])
        category = data.get('category', '')
        
        if not title or not content:
            return jsonify({'error': '제목과 내용을 입력해주세요.'}), 400
        
        import json
        tags_json = json.dumps(tags) if tags else None
        
        note = Note(
            user_id=current_user.id,
            title=title,
            content=content,
            tags=tags_json,
            category=category
        )
        
        db.session.add(note)
        db.session.commit()
        
        log_activity('메모 생성', f'제목: {title}')
        
        return jsonify({
            'success': True,
            'note': note.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'메모 생성 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/notes/update/<int:note_id>', methods=['PUT'])
@login_required
def update_note(note_id):
    """메모 수정"""
    try:
        note = Note.query.filter_by(id=note_id, user_id=current_user.id).first()
        if not note:
            return jsonify({'error': '메모를 찾을 수 없습니다.'}), 404
        
        data = request.get_json()
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        tags = data.get('tags', [])
        category = data.get('category', '')
        
        if not title or not content:
            return jsonify({'error': '제목과 내용을 입력해주세요.'}), 400
        
        import json
        note.title = title
        note.content = content
        note.tags = json.dumps(tags) if tags else None
        note.category = category
        note.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        log_activity('메모 수정', f'메모 ID: {note_id}')
        
        return jsonify({
            'success': True,
            'note': note.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'메모 수정 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/notes/delete/<int:note_id>', methods=['DELETE'])
@login_required
def delete_note(note_id):
    """메모 삭제"""
    try:
        note = Note.query.filter_by(id=note_id, user_id=current_user.id).first()
        if not note:
            return jsonify({'error': '메모를 찾을 수 없습니다.'}), 404
        
        db.session.delete(note)
        db.session.commit()
        
        log_activity('메모 삭제', f'메모 ID: {note_id}')
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'메모 삭제 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/notes/toggle-favorite/<int:note_id>', methods=['POST'])
@login_required
def toggle_note_favorite(note_id):
    """메모 즐겨찾기 토글"""
    try:
        note = Note.query.filter_by(id=note_id, user_id=current_user.id).first()
        if not note:
            return jsonify({'error': '메모를 찾을 수 없습니다.'}), 404
        
        note.is_favorite = not note.is_favorite
        note.updated_at = datetime.utcnow()
        db.session.commit()
        
        log_activity('메모 즐겨찾기 변경', f'메모 ID: {note_id}, 즐겨찾기: {note.is_favorite}')
        
        return jsonify({
            'success': True,
            'is_favorite': note.is_favorite
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'즐겨찾기 변경 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/api/notes/enhance/<int:note_id>', methods=['POST'])
@login_required
def enhance_note_with_ai(note_id):
    """AI로 메모 내용 확장"""
    try:
        note = Note.query.filter_by(id=note_id, user_id=current_user.id).first()
        if not note:
            return jsonify({'error': '메모를 찾을 수 없습니다.'}), 404
        
        # AI로 메모 확장
        prompt = f"""다음 메모를 더 자세하고 구조적으로 확장해주세요. 6학년 수준에 맞게 친근하고 이해하기 쉽게 작성해주세요:

제목: {note.title}
내용: {note.content}

확장된 내용을 제공해주세요."""
        
        enhanced_content = ai_service.chat(prompt, 'gpt-4o')
        
        # 확장된 내용으로 메모 업데이트
        note.content = enhanced_content
        note.updated_at = datetime.utcnow()
        db.session.commit()
        
        log_activity('메모 AI 확장', f'메모 ID: {note_id}')
        
        return jsonify({
            'success': True,
            'note': note.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'메모 확장 중 오류가 발생했습니다: {str(e)}'}), 500

# Enhanced Web Research
@app.route('/api/research/web-search', methods=['POST'])
@login_required
def web_research():
    data = request.get_json()
    query = data.get('query', '')
    num_results = data.get('num_results', 5)
    
    if not query:
        return jsonify({'error': '검색 쿼리를 입력해주세요.'}), 400
    
    try:
        # Simulate web research (in production, integrate with actual search API)
        research_results = []
        
        # This would be replaced with actual web search functionality
        sample_sources = [
            {'title': f'{query} 관련 학술 논문', 'url': 'https://example.com/paper1', 'reliability': 0.9},
            {'title': f'{query} 백과사전 정보', 'url': 'https://example.com/encyclopedia', 'reliability': 0.8},
            {'title': f'{query} 뉴스 기사', 'url': 'https://example.com/news', 'reliability': 0.7},
            {'title': f'{query} 블로그 포스트', 'url': 'https://example.com/blog', 'reliability': 0.6},
            {'title': f'{query} 커뮤니티 토론', 'url': 'https://example.com/forum', 'reliability': 0.5}
        ]
        
        for i, source in enumerate(sample_sources[:num_results]):
            research_results.append({
                'id': i + 1,
                'title': source['title'],
                'url': source['url'],
                'snippet': f'{query}에 대한 상세한 정보를 제공합니다. 이 자료는 학술적 목적으로 활용할 수 있습니다.',
                'reliability_score': source['reliability'],
                'source_type': '학술' if source['reliability'] > 0.8 else '일반'
            })
        
        log_activity('웹 연구', f'쿼리: {query}, 결과 수: {len(research_results)}')
        
        return jsonify({
            'success': True,
            'query': query,
            'results': research_results,
            'total_results': len(research_results)
        })
        
    except Exception as e:
        return jsonify({'error': f'웹 연구 중 오류가 발생했습니다: {str(e)}'}), 500
