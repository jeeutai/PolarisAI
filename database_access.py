import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tabulate import tabulate
from datetime import datetime, timedelta, timezone
from app import app, db
from models import User, ChatSession, ChatMessage, ActivityLog, Document, ResearchData, Note
from werkzeug.security import generate_password_hash
from sqlalchemy import func, desc, or_

class DatabaseManager:
    def __init__(self):
        self.app_context = app.app_context()
        self.app_context.push()

    @staticmethod
    def format_datetime(dt):
        return dt.strftime('%Y-%m-%d %H:%M:%S') if dt else 'N/A'
    
    def get_chat_statistics(self, session_id):
        session = ChatSession.query.get(session_id)
        if not session:
            return None
            
        messages = ChatMessage.query.filter_by(session_id=session_id).all()
        user_messages = [m for m in messages if m.role == 'user']
        ai_messages = [m for m in messages if m.role == 'assistant']
        
        return {
            'total_messages': len(messages),
            'user_messages': len(user_messages),
            'ai_messages': len(ai_messages),
            'avg_user_length': sum(len(m.content) for m in user_messages) / len(user_messages) if user_messages else 0,
            'avg_ai_length': sum(len(m.content) for m in ai_messages) / len(ai_messages) if ai_messages else 0,
            'first_message': min(messages, key=lambda x: x.created_at).created_at if messages else None,
            'last_message': max(messages, key=lambda x: x.created_at).created_at if messages else None
        }
    
    def get_user_statistics(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return None
            
        sessions = ChatSession.query.filter_by(user_id=user_id).all()
        total_messages = ChatMessage.query.join(ChatSession).filter(ChatSession.user_id == user_id).count()
        total_words = db.session.query(func.sum(func.length(ChatMessage.content))).join(ChatSession).filter(ChatSession.user_id == user_id).scalar() or 0
        
        return {
            'total_sessions': len(sessions),
            'total_messages': total_messages,
            'total_words': total_words,
            'avg_words_per_session': total_words / len(sessions) if sessions else 0,
            'first_session': min(sessions, key=lambda x: x.created_at).created_at if sessions else None,
            'last_session': max(sessions, key=lambda x: x.created_at).created_at if sessions else None,
            'activity_logs': ActivityLog.query.filter_by(user_id=user_id).count()
        }
    
    def get_system_statistics(self):
        current_time = datetime.now(timezone.utc)
        return {
            'total_users': User.query.count(),
            'active_users': User.query.filter_by(active=True).count(),
            'total_sessions': ChatSession.query.count(),
            'total_messages': ChatMessage.query.count(),
            'total_logs': ActivityLog.query.count(),
            'recent_active_users': User.query.filter(User.last_login > current_time - timedelta(days=7)).count(),
            'admin_count': User.query.filter_by(is_admin=True).count()
        }

    def list_users(self):
        users = User.query.all()
        table_data = []
        for user in users:
            table_data.append([
                user.id,
                user.username,
                user.email,
                user.full_name,
                user.school or 'N/A',
                user.grade or 'N/A',
                '예' if user.is_admin else '아니오',
                '활성' if user.active else '비활성',
                self.format_datetime(user.created_at)
            ])
        headers = ['ID', '사용자명', '이메일', '이름', '학교', '학년', '관리자', '상태', '생성일']
        return tabulate(table_data, headers=headers, tablefmt='grid')

    def list_chat_sessions(self):
        sessions = ChatSession.query.all()
        table_data = []
        for session in sessions:
            table_data.append([
                session.id,
                session.user.username,  # Join with User table
                session.title or 'N/A',
                self.format_datetime(session.created_at)
            ])
        headers = ['ID', '사용자', '제목', '생성일']
        return tabulate(table_data, headers=headers, tablefmt='grid')

    def list_activity_logs(self, limit=50):
        logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(limit).all()
        table_data = []
        for log in logs:
            table_data.append([
                log.id,
                log.user.username if log.user else 'N/A',
                log.action,
                log.details or 'N/A',
                self.format_datetime(log.created_at)
            ])
        headers = ['ID', '사용자', '액션', '상세', '시간']
        return tabulate(table_data, headers=headers, tablefmt='grid')

    def create_user(self, username, email, password, full_name, school=None, grade=None, is_admin=False):
        try:
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                full_name=full_name,
                school=school,
                grade=grade,
                is_admin=is_admin
            )
            db.session.add(user)
            db.session.commit()
            return True, "사용자가 생성되었습니다."
        except Exception as e:
            db.session.rollback()
            return False, f"사용자 생성 중 오류 발생: {str(e)}"

    def update_user(self, user_id, **kwargs):
        try:
            user = User.query.get(user_id)
            if not user:
                return False, "사용자를 찾을 수 없습니다."
            
            for key, value in kwargs.items():
                if hasattr(user, key):
                    if key == 'password':
                        user.password_hash = generate_password_hash(value)
                    else:
                        setattr(user, key, value)
            
            db.session.commit()
            return True, "사용자 정보가 업데이트되었습니다."
        except Exception as e:
            db.session.rollback()
            return False, f"사용자 업데이트 중 오류 발생: {str(e)}"

    def delete_user(self, user_id):
        try:
            user = User.query.get(user_id)
            if not user:
                return False, "사용자를 찾을 수 없습니다."
            
            db.session.delete(user)
            db.session.commit()
            return True, "사용자가 삭제되었습니다."
        except Exception as e:
            db.session.rollback()
            return False, f"사용자 삭제 중 오류 발생: {str(e)}"

    def delete_chat_session(self, session_id):
        try:
            session = ChatSession.query.get(session_id)
            if not session:
                return False, "채팅 세션을 찾을 수 없습니다."
            
            db.session.delete(session)
            db.session.commit()
            return True, "채팅 세션이 삭제되었습니다."
        except Exception as e:
            db.session.rollback()
            return False, f"채팅 세션 삭제 중 오류 발생: {str(e)}"

class DatabaseAccessGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.manager = DatabaseManager()
        self.ctx = app.app_context()  # Flask app context 저장
        self.ctx.push()  # app context 활성화
        self.setup_gui()

    def setup_gui(self):
        self.title("POLARIS AI 데이터베이스 관리 도구")
        self.geometry("1200x800")

        # 메뉴바 생성
        self.menubar = tk.Menu(self)
        self.config(menu=self.menubar)

        # 파일 메뉴
        file_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="파일", menu=file_menu)
        file_menu.add_command(label="새로고침", command=self.refresh_all)
        file_menu.add_separator()
        file_menu.add_command(label="종료", command=self.quit)

        # 도구 메뉴
        tools_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="도구", menu=tools_menu)
        tools_menu.add_command(label="시스템 통계", command=self.show_system_statistics)
        tools_menu.add_command(label="데이터베이스 백업", command=self.backup_database)

        # 상태바
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.update_status("준비")

        # 탭 생성
        self.tab_control = ttk.Notebook(self)
        
        # 대시보드 탭
        self.dashboard_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.dashboard_tab, text='대시보드')
        self.setup_dashboard_tab()
        
        # 사용자 관리 탭
        self.users_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.users_tab, text='사용자 관리')
        self.setup_users_tab()

        # 채팅 세션 탭
        self.sessions_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.sessions_tab, text='채팅 세션')
        self.setup_sessions_tab()

        # 활동 로그 탭
        self.logs_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.logs_tab, text='활동 로그')
        self.setup_logs_tab()

        self.tab_control.pack(expand=1, fill='both')

    def setup_users_tab(self):
        # 사용자 목록 표시
        self.users_frame = ttk.Frame(self.users_tab)
        self.users_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # 검색 프레임
        search_frame = ttk.Frame(self.users_frame)
        search_frame.pack(fill='x', pady=5)

        ttk.Label(search_frame, text="검색:").pack(side='left', padx=5)
        self.user_search_var = tk.StringVar()
        self.user_search_var.trace('w', self.filter_users)
        ttk.Entry(search_frame, textvariable=self.user_search_var).pack(side='left', fill='x', expand=True, padx=5)

        # 새 사용자 생성 버튼
        ttk.Button(search_frame, text="새 사용자 생성", command=self.show_create_user_dialog).pack(side='right', padx=5)

        # 사용자 목록 트리뷰
        columns = ('ID', '사용자명', '이메일', '이름', '학교', '학년', '관리자', '상태', '생성일')
        self.users_tree = ttk.Treeview(self.users_frame, columns=columns, show='headings')
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=100)

        # 스크롤바
        scrollbar = ttk.Scrollbar(self.users_frame, orient='vertical', command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=scrollbar.set)

        self.users_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # 컨텍스트 메뉴
        self.user_context_menu = tk.Menu(self, tearoff=0)
        self.user_context_menu.add_command(label="수정", command=self.edit_selected_user)
        self.user_context_menu.add_command(label="삭제", command=self.delete_selected_user)
        
        self.users_tree.bind("<Button-3>", self.show_user_context_menu)
        self.refresh_users()

    def setup_sessions_tab(self):
        self.sessions_frame = ttk.Frame(self.sessions_tab)
        self.sessions_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # 검색 프레임
        search_frame = ttk.Frame(self.sessions_frame)
        search_frame.pack(fill='x', pady=5)

        ttk.Label(search_frame, text="검색:").pack(side='left', padx=5)
        self.session_search_var = tk.StringVar()
        self.session_search_var.trace('w', self.filter_sessions)
        ttk.Entry(search_frame, textvariable=self.session_search_var).pack(side='left', fill='x', expand=True, padx=5)

        # 세션 목록 트리뷰
        columns = ('ID', '사용자', '제목', '생성일')
        self.sessions_tree = ttk.Treeview(self.sessions_frame, columns=columns, show='headings')
        for col in columns:
            self.sessions_tree.heading(col, text=col)
            self.sessions_tree.column(col, width=150)

        # 스크롤바
        scrollbar = ttk.Scrollbar(self.sessions_frame, orient='vertical', command=self.sessions_tree.yview)
        self.sessions_tree.configure(yscrollcommand=scrollbar.set)

        self.sessions_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # 컨텍스트 메뉴
        self.session_context_menu = tk.Menu(self, tearoff=0)
        self.session_context_menu.add_command(label="상세 보기", command=self.view_session_details)
        self.session_context_menu.add_command(label="삭제", command=self.delete_selected_session)
        
        self.sessions_tree.bind("<Button-3>", self.show_session_context_menu)
        self.refresh_sessions()

    def setup_logs_tab(self):
        self.logs_frame = ttk.Frame(self.logs_tab)
        self.logs_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # 필터 프레임
        filter_frame = ttk.Frame(self.logs_frame)
        filter_frame.pack(fill='x', pady=5)

        ttk.Label(filter_frame, text="검색:").pack(side='left', padx=5)
        self.log_search_var = tk.StringVar()
        self.log_search_var.trace('w', self.filter_logs)
        ttk.Entry(filter_frame, textvariable=self.log_search_var).pack(side='left', fill='x', expand=True, padx=5)

        # 로그 목록 트리뷰
        columns = ('ID', '사용자', '액션', '상세', '시간')
        self.logs_tree = ttk.Treeview(self.logs_frame, columns=columns, show='headings')
        for col in columns:
            self.logs_tree.heading(col, text=col)
            self.logs_tree.column(col, width=150)

        # 스크롤바
        scrollbar = ttk.Scrollbar(self.logs_frame, orient='vertical', command=self.logs_tree.yview)
        self.logs_tree.configure(yscrollcommand=scrollbar.set)

        self.logs_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.refresh_logs()

    def refresh_users(self):
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
            
        with app.app_context():
            users = User.query.all()
            for user in users:
                self.users_tree.insert('', 'end', values=(
                    user.id,
                    user.username,
                    user.email,
                    user.full_name,
                    user.school or '-',
                    user.grade or '-',
                    '예' if user.is_admin else '아니오',
                    '활성' if user.active else '비활성',
                    user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else 'N/A'
                ))

    def refresh_sessions(self):
        for item in self.sessions_tree.get_children():
            self.sessions_tree.delete(item)
            
        with app.app_context():
            sessions = ChatSession.query.all()
            for session in sessions:
                self.sessions_tree.insert('', 'end', values=(
                    session.id,
                    session.user.username,
                    session.title or '-',
                    session.created_at.strftime('%Y-%m-%d %H:%M:%S') if session.created_at else 'N/A'
                ))

    def refresh_logs(self):
        for item in self.logs_tree.get_children():
            self.logs_tree.delete(item)
            
        with app.app_context():
            logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(100).all()
            for log in logs:
                self.logs_tree.insert('', 'end', values=(
                    log.id,
                    log.user.username if log.user else 'N/A',
                    log.action,
                    log.details or '-',
                    log.created_at.strftime('%Y-%m-%d %H:%M:%S') if log.created_at else 'N/A'
                ))

    def filter_users(self, *args):
        search_term = self.user_search_var.get().lower()
        for item in self.users_tree.get_children():
            values = self.users_tree.item(item)['values']
            if any(str(v).lower().find(search_term) != -1 for v in values):
                self.users_tree.reattach(item, '', 'end')
            else:
                self.users_tree.detach(item)

    def filter_sessions(self, *args):
        search_term = self.session_search_var.get().lower()
        for item in self.sessions_tree.get_children():
            values = self.sessions_tree.item(item)['values']
            if any(str(v).lower().find(search_term) != -1 for v in values):
                self.sessions_tree.reattach(item, '', 'end')
            else:
                self.sessions_tree.detach(item)

    def filter_logs(self, *args):
        search_term = self.log_search_var.get().lower()
        for item in self.logs_tree.get_children():
            values = self.logs_tree.item(item)['values']
            if any(str(v).lower().find(search_term) != -1 for v in values):
                self.logs_tree.reattach(item, '', 'end')
            else:
                self.logs_tree.detach(item)

    def show_user_context_menu(self, event):
        item = self.users_tree.identify_row(event.y)
        if item:
            self.users_tree.selection_set(item)
            self.user_context_menu.post(event.x_root, event.y_root)

    def show_session_context_menu(self, event):
        item = self.sessions_tree.identify_row(event.y)
        if item:
            self.sessions_tree.selection_set(item)
            self.session_context_menu.post(event.x_root, event.y_root)

    def show_create_user_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("새 사용자 생성")
        dialog.geometry("400x500")

        ttk.Label(dialog, text="사용자명:").pack(pady=5)
        username_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=username_var).pack(fill='x', padx=20)

        ttk.Label(dialog, text="이메일:").pack(pady=5)
        email_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=email_var).pack(fill='x', padx=20)

        ttk.Label(dialog, text="비밀번호:").pack(pady=5)
        password_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=password_var, show="*").pack(fill='x', padx=20)

        ttk.Label(dialog, text="이름:").pack(pady=5)
        fullname_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=fullname_var).pack(fill='x', padx=20)

        ttk.Label(dialog, text="학교:").pack(pady=5)
        school_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=school_var).pack(fill='x', padx=20)

        ttk.Label(dialog, text="학년:").pack(pady=5)
        grade_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=grade_var).pack(fill='x', padx=20)

        admin_var = tk.BooleanVar()
        ttk.Checkbutton(dialog, text="관리자 권한", variable=admin_var).pack(pady=10)

        def save_user():
            with app.app_context():
                success, message = self.manager.create_user(
                    username=username_var.get(),
                    email=email_var.get(),
                    password=password_var.get(),
                    full_name=fullname_var.get(),
                    school=school_var.get(),
                    grade=grade_var.get(),
                    is_admin=admin_var.get()
                )
                if success:
                    messagebox.showinfo("성공", message)
                    dialog.destroy()
                    self.refresh_users()
                else:
                    messagebox.showerror("오류", message)

        ttk.Button(dialog, text="저장", command=save_user).pack(pady=20)

    def edit_selected_user(self):
        selected = self.users_tree.selection()
        if not selected:
            return
        
        user_id = self.users_tree.item(selected[0])['values'][0]
        with app.app_context():
            user = User.query.get(user_id)
            if not user:
                messagebox.showerror("오류", "사용자를 찾을 수 없습니다.")
                return

            dialog = tk.Toplevel(self)
            dialog.title(f"사용자 수정 - {user.username}")
            dialog.geometry("400x500")

            ttk.Label(dialog, text="사용자명:").pack(pady=5)
            username_var = tk.StringVar(value=user.username)
            ttk.Entry(dialog, textvariable=username_var).pack(fill='x', padx=20)

            ttk.Label(dialog, text="이메일:").pack(pady=5)
            email_var = tk.StringVar(value=user.email)
            ttk.Entry(dialog, textvariable=email_var).pack(fill='x', padx=20)

            ttk.Label(dialog, text="새 비밀번호 (변경 시에만 입력):").pack(pady=5)
            password_var = tk.StringVar()
            ttk.Entry(dialog, textvariable=password_var, show="*").pack(fill='x', padx=20)

            ttk.Label(dialog, text="이름:").pack(pady=5)
            fullname_var = tk.StringVar(value=user.full_name)
            ttk.Entry(dialog, textvariable=fullname_var).pack(fill='x', padx=20)

            ttk.Label(dialog, text="학교:").pack(pady=5)
            school_var = tk.StringVar(value=user.school or '')
            ttk.Entry(dialog, textvariable=school_var).pack(fill='x', padx=20)

            ttk.Label(dialog, text="학년:").pack(pady=5)
            grade_var = tk.StringVar(value=user.grade or '')
            ttk.Entry(dialog, textvariable=grade_var).pack(fill='x', padx=20)

            admin_var = tk.BooleanVar(value=user.is_admin)
            ttk.Checkbutton(dialog, text="관리자 권한", variable=admin_var).pack(pady=10)

            active_var = tk.BooleanVar(value=user.active)
            ttk.Checkbutton(dialog, text="활성 상태", variable=active_var).pack(pady=5)

            def save_changes():
                with app.app_context():
                    updates = {
                        'username': username_var.get(),
                        'email': email_var.get(),
                        'full_name': fullname_var.get(),
                        'school': school_var.get(),
                        'grade': grade_var.get(),
                        'is_admin': admin_var.get(),
                        'active': active_var.get()
                    }
                    
                    if password_var.get():
                        updates['password'] = password_var.get()
                    
                    success, message = self.manager.update_user(user.id, **updates)
                    if success:
                        messagebox.showinfo("성공", message)
                        dialog.destroy()
                        self.refresh_users()
                    else:
                        messagebox.showerror("오류", message)

            ttk.Button(dialog, text="저장", command=save_changes).pack(pady=20)

    def delete_selected_user(self):
        selected = self.users_tree.selection()
        if not selected:
            return
        
        user_id = self.users_tree.item(selected[0])['values'][0]
        if messagebox.askyesno("확인", "정말로 이 사용자를 삭제하시겠습니까?"):
            with app.app_context():
                success, message = self.manager.delete_user(user_id)
                if success:
                    messagebox.showinfo("성공", message)
                    self.refresh_users()
                else:
                    messagebox.showerror("오류", message)

    def view_session_details(self):
        selected = self.sessions_tree.selection()
        if not selected:
            return
        
        session_id = self.sessions_tree.item(selected[0])['values'][0]
        with app.app_context():
            session = ChatSession.query.get(session_id)
            if not session:
                messagebox.showerror("오류", "채팅 세션을 찾을 수 없습니다.")
                return

            dialog = tk.Toplevel(self)
            dialog.title(f"채팅 세션 상세 - {session.title or 'Untitled'}")
            dialog.geometry("600x400")

            # 세션 정보
            info_frame = ttk.Frame(dialog)
            info_frame.pack(fill='x', padx=10, pady=5)
            
            ttk.Label(info_frame, text=f"ID: {session.id}").pack(anchor='w')
            ttk.Label(info_frame, text=f"사용자: {session.user.username}").pack(anchor='w')
            ttk.Label(info_frame, text=f"생성일: {session.created_at.strftime('%Y-%m-%d %H:%M:%S')}").pack(anchor='w')

            # 채팅 메시지
            ttk.Label(dialog, text="채팅 내용:").pack(anchor='w', padx=10)
            
            chat_frame = ttk.Frame(dialog)
            chat_frame.pack(fill='both', expand=True, padx=10, pady=5)
            
            chat_text = scrolledtext.ScrolledText(chat_frame)
            chat_text.pack(fill='both', expand=True)
            
            messages = ChatMessage.query.filter_by(session_id=session.id).order_by(ChatMessage.created_at).all()
            for msg in messages:
                chat_text.insert('end', f"{msg.role}: {msg.content}\n\n")
            
            chat_text.config(state='disabled')

    def delete_selected_session(self):
        selected = self.sessions_tree.selection()
        if not selected:
            return
        
        session_id = self.sessions_tree.item(selected[0])['values'][0]
        if messagebox.askyesno("확인", "정말로 이 채팅 세션을 삭제하시겠습니까?"):
            with app.app_context():
                success, message = self.manager.delete_chat_session(session_id)
                if success:
                    messagebox.showinfo("성공", message)
                    self.refresh_sessions()
                else:
                    messagebox.showerror("오류", message)

    def setup_dashboard_tab(self):
        self.dashboard_frame = ttk.Frame(self.dashboard_tab)
        self.dashboard_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # 시스템 통계
        stats_frame = ttk.LabelFrame(self.dashboard_frame, text="시스템 통계")
        stats_frame.pack(fill='x', pady=5)

        self.stats_labels = {}
        stats_grid = [
            ("전체 사용자:", "total_users"),
            ("활성 사용자:", "active_users"),
            ("전체 세션:", "total_sessions"),
            ("전체 메시지:", "total_messages"),
            ("전체 로그:", "total_logs"),
            ("최근 활성 사용자:", "recent_active_users"),
            ("관리자 수:", "admin_count")
        ]

        for i, (label, key) in enumerate(stats_grid):
            ttk.Label(stats_frame, text=label).grid(row=i//3, column=(i%3)*2, padx=5, pady=2, sticky='e')
            value_label = ttk.Label(stats_frame, text="로딩 중...")
            value_label.grid(row=i//3, column=(i%3)*2+1, padx=5, pady=2, sticky='w')
            self.stats_labels[key] = value_label

        # 새로고침 버튼
        ttk.Button(stats_frame, text="새로고침", command=self.refresh_dashboard).grid(
            row=len(stats_grid)//3 + 1, 
            column=0, 
            columnspan=6, 
            pady=10
        )

        self.refresh_dashboard()

    def refresh_dashboard(self):
        stats = self.manager.get_system_statistics()
        for key, label in self.stats_labels.items():
            label.config(text=str(stats.get(key, 'N/A')))

    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_users()
        self.refresh_sessions()
        self.refresh_logs()
        self.update_status("모든 데이터가 새로고침되었습니다.")

    def update_status(self, message):
        self.status_var.set(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}")

    def backup_database(self):
        try:
            import shutil
            from datetime import datetime
            
            backup_dir = os.path.join(os.path.dirname(__file__), 'backups')
            os.makedirs(backup_dir, exist_ok=True)
            
            db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
            backup_path = os.path.join(backup_dir, f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
            
            shutil.copy2(db_path, backup_path)
            self.update_status(f"데이터베이스가 백업되었습니다: {os.path.basename(backup_path)}")
            messagebox.showinfo("백업 완료", f"데이터베이스가 백업되었습니다:\n{backup_path}")
        except Exception as e:
            messagebox.showerror("백업 오류", f"데이터베이스 백업 중 오류가 발생했습니다:\n{str(e)}")

    def show_system_statistics(self):
        stats = self.manager.get_system_statistics()
        
        dialog = tk.Toplevel(self)
        dialog.title("시스템 통계")
        dialog.geometry("500x400")
        
        text_widget = scrolledtext.ScrolledText(dialog, wrap=tk.WORD)
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        
        text_widget.insert('end', "=== POLARIS AI 시스템 통계 ===\n\n")
        for key, value in stats.items():
            text_widget.insert('end', f"{key}: {value}\n")
        
        text_widget.config(state='disabled')

    def view_session_details(self):
        selected = self.sessions_tree.selection()
        if not selected:
            return
        
        session_id = self.sessions_tree.item(selected[0])['values'][0]
        
        dialog = tk.Toplevel(self)
        dialog.title(f"채팅 세션 상세 정보")
        dialog.geometry("800x600")

        # 노트북 위젯 생성
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)

        # 채팅 내용 탭
        chat_tab = ttk.Frame(notebook)
        notebook.add(chat_tab, text='채팅 내용')

        # 통계 탭
        stats_tab = ttk.Frame(notebook)
        notebook.add(stats_tab, text='통계')

        # 채팅 내용 표시
        chat_frame = ttk.Frame(chat_tab)
        chat_frame.pack(fill='both', expand=True, padx=5, pady=5)

        session = ChatSession.query.get(session_id)
        if not session:
            messagebox.showerror("오류", "채팅 세션을 찾을 수 없습니다.")
            return

        # 세션 정보
        info_frame = ttk.LabelFrame(chat_frame, text="세션 정보")
        info_frame.pack(fill='x', pady=5)
        
        ttk.Label(info_frame, text=f"ID: {session.id}").pack(anchor='w', padx=5)
        ttk.Label(info_frame, text=f"사용자: {session.user.username}").pack(anchor='w', padx=5)
        ttk.Label(info_frame, text=f"생성일: {session.created_at.strftime('%Y-%m-%d %H:%M:%S')}").pack(anchor='w', padx=5)

        # 채팅 메시지
        msg_frame = ttk.LabelFrame(chat_frame, text="대화 내용")
        msg_frame.pack(fill='both', expand=True, pady=5)
        
        chat_text = scrolledtext.ScrolledText(msg_frame)
        chat_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        messages = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at).all()
        for msg in messages:
            timestamp = msg.created_at.strftime('%H:%M:%S')
            if msg.role == 'user':
                chat_text.insert('end', f"[{timestamp}] 사용자: ", 'user')
            else:
                chat_text.insert('end', f"[{timestamp}] AI: ", 'assistant')
            chat_text.insert('end', f"{msg.content}\n\n")
        
        chat_text.tag_configure('user', foreground='blue')
        chat_text.tag_configure('assistant', foreground='green')
        chat_text.config(state='disabled')

        # 통계 표시
        stats = self.manager.get_chat_statistics(session_id)
        if stats:
            stats_frame = ttk.Frame(stats_tab)
            stats_frame.pack(fill='both', expand=True, padx=10, pady=10)

            stats_text = scrolledtext.ScrolledText(stats_frame)
            stats_text.pack(fill='both', expand=True)
            
            stats_text.insert('end', "=== 채팅 세션 통계 ===\n\n")
            stats_text.insert('end', f"총 메시지 수: {stats['total_messages']}\n")
            stats_text.insert('end', f"사용자 메시지: {stats['user_messages']}\n")
            stats_text.insert('end', f"AI 메시지: {stats['ai_messages']}\n")
            stats_text.insert('end', f"평균 사용자 메시지 길이: {stats['avg_user_length']:.0f} 글자\n")
            stats_text.insert('end', f"평균 AI 메시지 길이: {stats['avg_ai_length']:.0f} 글자\n")
            if stats['first_message']:
                stats_text.insert('end', f"첫 메시지 시간: {stats['first_message'].strftime('%Y-%m-%d %H:%M:%S')}\n")
            if stats['last_message']:
                stats_text.insert('end', f"마지막 메시지 시간: {stats['last_message'].strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            stats_text.config(state='disabled')

if __name__ == '__main__':
    gui = DatabaseAccessGUI()
    try:
        gui.mainloop()
    finally:
        # 프로그램 종료 시 app context 정리
        if hasattr(gui, 'ctx'):
            gui.ctx.pop()
