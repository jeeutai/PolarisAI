
import pandas as pd
from datetime import datetime
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from app import app, db
from models import User, ChatSession, ChatMessage, ActivityLog, Document, ResearchData, Note
import json

def _write_dataframe_to_sheet(ws, df, title):
    """엑셀 시트에 데이터프레임을 스타일과 함께 작성"""
    # 제목 추가
    ws.append([title])
    title_cell = ws[f'A{ws.max_row}']
    title_cell.font = Font(bold=True, size=14)
    title_cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
    
    # 빈 줄 추가
    ws.append([])
    
    # 헤더 추가
    if not df.empty:
        headers = list(df.columns)
        ws.append(headers)
        
        # 헤더 스타일 적용
        header_row = ws.max_row
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col_num)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E6E6FA", end_color="E6E6FA", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
            cell.border = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin")
            )
        
        # 데이터 추가
        for row_data in df.values:
            ws.append([str(val) if val is not None else '' for val in row_data])
        
        # 데이터 셀 스타일 적용
        for row in range(header_row + 1, ws.max_row + 1):
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=row, column=col)
                cell.border = Border(
                    left=Side(style="thin"),
                    right=Side(style="thin"),
                    top=Side(style="thin"),
                    bottom=Side(style="thin")
                )
                cell.alignment = Alignment(wrap_text=True)
    
    # 컬럼 너비 자동 조정
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width

def export_all_data():
    """모든 데이터를 엑셀 파일로 내보내기"""
    try:
        with app.app_context():
            # 엑셀 워크북 생성
            wb = Workbook()
            wb.remove(wb.active)  # 기본 시트 제거
            
            # 1. 사용자 데이터 내보내기
            users_data = []
            users = db.session.query(User).order_by(User.created_at.desc()).all()
            for user in users:
                users_data.append({
                    '사용자ID': user.id,
                    '사용자명': user.username,
                    '이메일': user.email,
                    '전체이름': user.full_name,
                    '학교': user.school or '정보없음',
                    '학년': user.grade or '정보없음',
                    '학생ID': user.student_id or '정보없음',
                    '관리자여부': '예' if user.is_admin else '아니오',
                    '활성상태': '활성' if user.is_active else '비활성',
                    '가입일시': user.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    '최종로그인': user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else '기록없음'
                })
            
            if users_data:
                df_users = pd.DataFrame(users_data)
                ws_users = wb.create_sheet("사용자정보")
                _write_dataframe_to_sheet(ws_users, df_users, "POLARIS AI 사용자 정보")
            
            # 2. 채팅 세션 데이터 내보내기
            sessions_data = []
            sessions = db.session.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
            for session in sessions:
                user = db.session.query(User).get(session.user_id)
                message_count = db.session.query(ChatMessage).filter_by(session_id=session.id).count()
                sessions_data.append({
                    '세션ID': session.id,
                    '사용자명': user.username if user else '알수없음',
                    '사용자이메일': user.email if user else '알수없음',
                    '제목': session.title,
                    '생성일시': session.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    '최종수정': session.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                    '메시지수': message_count
                })
            
            if sessions_data:
                df_sessions = pd.DataFrame(sessions_data)
                ws_sessions = wb.create_sheet("채팅세션")
                _write_dataframe_to_sheet(ws_sessions, df_sessions, "채팅 세션 정보")
            
            # 3. 채팅 메시지 데이터 내보내기 (최근 1000개)
            messages_data = []
            messages = db.session.query(ChatMessage).order_by(ChatMessage.created_at.desc()).limit(1000).all()
            for msg in messages:
                session = db.session.query(ChatSession).get(msg.session_id)
                user = db.session.query(User).get(session.user_id) if session else None
                messages_data.append({
                    '메시지ID': msg.id,
                    '세션ID': msg.session_id,
                    '사용자명': user.username if user else '알수없음',
                    '세션제목': session.title if session else '알수없음',
                    '역할': msg.role,
                    '내용미리보기': msg.content[:100] + ('...' if len(msg.content) > 100 else ''),
                    '사용모델': msg.model_used or '없음',
                    '신뢰도점수': f'{msg.reliability_score:.2f}' if msg.reliability_score else '없음',
                    '표절점수': f'{msg.plagiarism_score:.2f}' if msg.plagiarism_score else '없음',
                    '처리시간': f'{msg.processing_time:.2f}초' if msg.processing_time else '없음',
                    '생성일시': msg.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            if messages_data:
                df_messages = pd.DataFrame(messages_data)
                ws_messages = wb.create_sheet("채팅메시지")
                _write_dataframe_to_sheet(ws_messages, df_messages, "채팅 메시지 (최근 1000개)")
            
            # 4. 활동 로그 데이터 내보내기 (최근 500개)
            logs_data = []
            logs = db.session.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(500).all()
            for log in logs:
                user = db.session.query(User).get(log.user_id)
                logs_data.append({
                    '로그ID': log.id,
                    '사용자명': user.username if user else '알수없음',
                    '활동': log.action,
                    '상세내용': log.details or '없음',
                    'IP주소': log.ip_address or '없음',
                    '사용자에이전트': (log.user_agent[:50] + '...') if log.user_agent and len(log.user_agent) > 50 else (log.user_agent or '없음'),
                    '세션ID': log.session_id or '없음',
                    '일시': log.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            if logs_data:
                df_logs = pd.DataFrame(logs_data)
                ws_logs = wb.create_sheet("활동로그")
                _write_dataframe_to_sheet(ws_logs, df_logs, "활동 로그 (최근 500개)")
            
            # 5. 문서 데이터 내보내기
            docs_data = []
            documents = db.session.query(Document).order_by(Document.updated_at.desc()).all()
            for doc in documents:
                user = db.session.query(User).get(doc.user_id)
                docs_data.append({
                    '문서ID': doc.id,
                    '사용자명': user.username if user else '알수없음',
                    '제목': doc.title,
                    '파일형식': doc.file_type or '없음',
                    '내용미리보기': (doc.content[:100] + '...') if doc.content and len(doc.content) > 100 else (doc.content or '없음'),
                    '생성일시': doc.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    '수정일시': doc.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            if docs_data:
                df_docs = pd.DataFrame(docs_data)
                ws_docs = wb.create_sheet("문서자료")
                _write_dataframe_to_sheet(ws_docs, df_docs, "문서 자료")
            
            # 6. 연구 데이터 내보내기
            research_data = []
            research_items = db.session.query(ResearchData).order_by(ResearchData.created_at.desc()).all()
            for item in research_items:
                user = db.session.query(User).get(item.user_id)
                research_data.append({
                    '연구ID': item.id,
                    '사용자명': user.username if user else '알수없음',
                    '검색쿼리': item.query,
                    'URL': item.url or '없음',
                    '제목': item.title or '없음',
                    '요약': (item.summary[:100] + '...') if item.summary and len(item.summary) > 100 else (item.summary or '없음'),
                    '신뢰도': f'{item.source_reliability:.2f}' if item.source_reliability else '없음',
                    '생성일시': item.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            if research_data:
                df_research = pd.DataFrame(research_data)
                ws_research = wb.create_sheet("연구자료")
                _write_dataframe_to_sheet(ws_research, df_research, "연구 자료")
            
            # 7. 메모 데이터 내보내기
            notes_data = []
            notes = db.session.query(Note).order_by(Note.updated_at.desc()).all()
            for note in notes:
                user = db.session.query(User).get(note.user_id)
                # 태그 처리
                tags_list = []
                if note.tags:
                    try:
                        tags_list = json.loads(note.tags)
                    except:
                        tags_list = []
                
                notes_data.append({
                    '메모ID': note.id,
                    '사용자명': user.username if user else '알수없음',
                    '제목': note.title,
                    '내용미리보기': (note.content[:100] + '...') if len(note.content) > 100 else note.content,
                    '태그': ', '.join(tags_list) if tags_list else '없음',
                    '카테고리': note.category or '없음',
                    '즐겨찾기': '예' if note.is_favorite else '아니오',
                    '생성일시': note.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    '수정일시': note.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            if notes_data:
                df_notes = pd.DataFrame(notes_data)
                ws_notes = wb.create_sheet("메모자료")
                _write_dataframe_to_sheet(ws_notes, df_notes, "메모 자료")
            
            # 8. 시스템 요약 정보 시트
            summary_data = []
            summary_data.append({
                '항목': '총 사용자 수',
                '값': len(users_data),
                '상세': f'활성: {sum(1 for u in users_data if u["활성상태"] == "활성")}, 비활성: {sum(1 for u in users_data if u["활성상태"] == "비활성")}'
            })
            summary_data.append({
                '항목': '총 채팅 세션 수',
                '값': len(sessions_data),
                '상세': f'평균 메시지 수: {sum(s["메시지수"] for s in sessions_data) / len(sessions_data):.1f}' if sessions_data else '0'
            })
            summary_data.append({
                '항목': '총 메시지 수',
                '값': len(messages_data),
                '상세': f'사용자: {sum(1 for m in messages_data if m["역할"] == "user")}, AI: {sum(1 for m in messages_data if m["역할"] == "assistant")}'
            })
            summary_data.append({
                '항목': '총 문서 수',
                '값': len(docs_data),
                '상세': '사용자가 생성한 문서 및 보고서'
            })
            summary_data.append({
                '항목': '총 연구 자료 수',
                '값': len(research_data),
                '상세': '웹 스크래핑 및 연구 데이터'
            })
            summary_data.append({
                '항목': '총 메모 수',
                '값': len(notes_data),
                '상세': f'즐겨찾기: {sum(1 for n in notes_data if n["즐겨찾기"] == "예")}'
            })
            summary_data.append({
                '항목': '백업 생성 일시',
                '값': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '상세': 'POLARIS AI 시스템 전체 백업'
            })
            
            df_summary = pd.DataFrame(summary_data)
            ws_summary = wb.create_sheet("시스템요약", 0)  # 첫 번째 시트로 설정
            _write_dataframe_to_sheet(ws_summary, df_summary, "POLARIS AI 시스템 백업 요약")
            
            # 백업 파일 저장
            backup_dir = 'backups'
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            filename = f'polaris_ai_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
            file_path = os.path.join(backup_dir, filename)
            
            wb.save(file_path)
            
            print(f"✅ 백업 완료: {file_path}")
            print(f"📊 백업 데이터 요약:")
            print(f"   - 사용자: {len(users_data)}명")
            print(f"   - 채팅 세션: {len(sessions_data)}개")
            print(f"   - 메시지: {len(messages_data)}개")
            print(f"   - 문서: {len(docs_data)}개")
            print(f"   - 연구자료: {len(research_data)}개")
            print(f"   - 메모: {len(notes_data)}개")
            
            return file_path
            
    except Exception as e:
        print(f"❌ 백업 생성 중 오류 발생: {str(e)}")
        raise e

def view_all_data():
    """터미널에서 모든 데이터 조회 - 구체적이고 자세한 정보"""
    try:
        with app.app_context():
            print("=" * 100)
            print("🌟 POLARIS AI 데이터베이스 현황 - 상세 보고서")
            print("=" * 100)
            
            # 사용자 현황 - 구체적으로
            users = db.session.query(User).all()
            active_users = [u for u in users if u.is_active]
            admin_users = [u for u in users if u.is_admin]
            
            print(f"\n👥 사용자 현황 (상세):")
            print(f"   - 전체 사용자: {len(users)}명")
            print(f"   - 활성 사용자: {len(active_users)}명 ({len(active_users)/len(users)*100:.1f}%)" if users else "   - 활성 사용자: 0명")
            print(f"   - 관리자: {len(admin_users)}명")
            print(f"   - 일반 사용자: {len(users) - len(admin_users)}명")
            
            # 최근 가입자 정보
            recent_users = db.session.query(User).order_by(User.created_at.desc()).limit(3).all()
            if recent_users:
                print(f"   📅 최근 가입자:")
                for user in recent_users:
                    print(f"      • {user.username} ({user.full_name}) - {user.created_at.strftime('%Y-%m-%d')}")
            
            # 채팅 현황 - 구체적으로
            sessions = db.session.query(ChatSession).all()
            messages = db.session.query(ChatMessage).all()
            user_messages = [m for m in messages if m.role == 'user']
            ai_messages = [m for m in messages if m.role == 'assistant']
            
            print(f"\n💬 채팅 현황 (상세):")
            print(f"   - 총 세션: {len(sessions)}개")
            print(f"   - 총 메시지: {len(messages)}개")
            print(f"     └ 사용자 메시지: {len(user_messages)}개")
            print(f"     └ AI 응답: {len(ai_messages)}개")
            print(f"   - 평균 세션당 메시지: {len(messages)/len(sessions):.1f}개" if sessions else "   - 평균 세션당 메시지: 0개")
            
            # AI 모델 사용 통계
            model_usage = {}
            for msg in ai_messages:
                if msg.model_used:
                    model_usage[msg.model_used] = model_usage.get(msg.model_used, 0) + 1
            
            if model_usage:
                print(f"   🤖 AI 모델 사용 통계:")
                for model, count in sorted(model_usage.items(), key=lambda x: x[1], reverse=True):
                    percentage = count / len(ai_messages) * 100
                    print(f"      • {model}: {count}회 ({percentage:.1f}%)")
            
            # 최근 활동 세션
            recent_sessions = db.session.query(ChatSession).order_by(ChatSession.updated_at.desc()).limit(3).all()
            if recent_sessions:
                print(f"   📝 최근 활동 세션:")
                for session in recent_sessions:
                    user = db.session.query(User).get(session.user_id)
                    msg_count = db.session.query(ChatMessage).filter_by(session_id=session.id).count()
                    print(f"      • \"{session.title}\" - {user.username if user else '알수없음'} ({msg_count}개 메시지)")
            
            # 콘텐츠 현황 - 구체적으로
            documents = db.session.query(Document).all()
            research_data = db.session.query(ResearchData).all()
            notes = db.session.query(Note).all()
            favorite_notes = [n for n in notes if n.is_favorite]
            
            print(f"\n📚 콘텐츠 현황 (상세):")
            print(f"   - 문서: {len(documents)}개")
            
            # 문서 타입별 통계
            if documents:
                doc_types = {}
                for doc in documents:
                    doc_type = doc.file_type or '알수없음'
                    doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
                print(f"     └  문서 타입별:")
                for doc_type, count in doc_types.items():
                    print(f"        • {doc_type}: {count}개")
            
            print(f"   - 연구자료: {len(research_data)}개")
            
            # 연구 데이터 신뢰도 평균
            if research_data:
                reliable_data = [r for r in research_data if r.source_reliability and r.source_reliability >= 0.7]
                avg_reliability = sum(r.source_reliability for r in research_data if r.source_reliability) / len([r for r in research_data if r.source_reliability])
                print(f"     └ 평균 신뢰도: {avg_reliability:.2f}/1.0")
                print(f"     └ 고신뢰도 자료(0.7+): {len(reliable_data)}개")
            
            print(f"   - 메모: {len(notes)}개")
            print(f"     └ 즐겨찾기: {len(favorite_notes)}개")
            
            # 카테고리별 메모 통계
            if notes:
                note_categories = {}
                for note in notes:
                    category = note.category or '미분류'
                    note_categories[category] = note_categories.get(category, 0) + 1
                print(f"     └ 카테고리별:")
                for category, count in note_categories.items():
                    print(f"        • {category}: {count}개")
            
            # 활동 현황 - 구체적으로
            activities = db.session.query(ActivityLog).all()
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            recent_activities = db.session.query(ActivityLog).filter(ActivityLog.created_at >= today).all()
            
            print(f"\n📊 활동 현황 (상세):")
            print(f"   - 총 활동 로그: {len(activities)}개")
            print(f"   - 오늘 활동: {len(recent_activities)}개")
            
            # 활동 타입별 통계
            if activities:
                activity_types = {}
                for activity in activities:
                    activity_types[activity.action] = activity_types.get(activity.action, 0) + 1
                
                print(f"   📈 주요 활동 타입:")
                sorted_activities = sorted(activity_types.items(), key=lambda x: x[1], reverse=True)[:5]
                for activity_type, count in sorted_activities:
                    print(f"      • {activity_type}: {count}회")
            
            # 성능 및 품질 지표
            print(f"\n🎯 시스템 성능 지표:")
            
            # 신뢰도 점수 분석
            reliability_scores = [m.reliability_score for m in ai_messages if m.reliability_score]
            if reliability_scores:
                avg_reliability = sum(reliability_scores) / len(reliability_scores)
                high_reliability = len([s for s in reliability_scores if s >= 0.8])
                print(f"   - 평균 AI 응답 신뢰도: {avg_reliability:.3f}/1.0")
                print(f"   - 고신뢰도 응답(0.8+): {high_reliability}개 ({high_reliability/len(reliability_scores)*100:.1f}%)")
            
            # 표절 점수 분석
            plagiarism_scores = [m.plagiarism_score for m in ai_messages if m.plagiarism_score]
            if plagiarism_scores:
                avg_plagiarism = sum(plagiarism_scores) / len(plagiarism_scores)
                low_plagiarism = len([s for s in plagiarism_scores if s <= 0.2])
                print(f"   - 평균 표절률: {avg_plagiarism:.3f}/1.0 (낮을수록 좋음)")
                print(f"   - 저표절률 응답(0.2 이하): {low_plagiarism}개 ({low_plagiarism/len(plagiarism_scores)*100:.1f}%)")
            
            # 응답 시간 분석
            processing_times = [m.processing_time for m in ai_messages if m.processing_time]
            if processing_times:
                avg_time = sum(processing_times) / len(processing_times)
                fast_responses = len([t for t in processing_times if t <= 3.0])
                print(f"   - 평균 응답 시간: {avg_time:.2f}초")
                print(f"   - 빠른 응답(3초 이하): {fast_responses}개 ({fast_responses/len(processing_times)*100:.1f}%)")
            
            # 데이터베이스 상태
            print(f"\n💾 데이터베이스 상태:")
            total_records = len(users) + len(sessions) + len(messages) + len(activities) + len(documents) + len(research_data) + len(notes)
            print(f"   - 전체 레코드 수: {total_records:,}개")
            print(f"   - 데이터베이스 크기 추정: 약 {total_records * 0.5:.1f}KB")
            
            print(f"\n📅 마지막 업데이트: {datetime.now().strftime('%Y년 %m월 %d일 %H시 %M분 %S초')}")
            print("=" * 100)
            
    except Exception as e:
        print(f"❌ 데이터 조회 중 오류 발생: {str(e)}")
        import traceback
        print(f"상세 오류: {traceback.format_exc()}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'backup':
        export_all_data()
    else:
        view_all_data()
