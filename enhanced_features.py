"""
Enhanced Features Module for POLARIS AI
Provides additional utilities and advanced functionality
"""

import json
import csv
import io
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import re

class AdvancedAnalytics:
    """Advanced analytics and insights for academic content"""
    
    def __init__(self):
        self.korean_connectors = [
            '그러나', '하지만', '그러므로', '따라서', '또한', '게다가', 
            '예를 들어', '즉', '결국', '결과적으로', '반면에', '대신에'
        ]
        
        self.academic_phrases = [
            '연구에 따르면', '분석 결과', '실험을 통해', '조사에서 나타난',
            '이론적으로', '실증적으로', '객관적으로', '주관적으로'
        ]
    
    def analyze_korean_writing_structure(self, text: str) -> Dict[str, Any]:
        """Analyze Korean academic writing structure"""
        sentences = re.split(r'[.!?]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Analyze sentence patterns
        connector_usage = sum(1 for s in sentences for conn in self.korean_connectors if conn in s)
        academic_phrase_usage = sum(1 for s in sentences for phrase in self.academic_phrases if phrase in s)
        
        # Analyze paragraph structure
        paragraphs = text.split('\n\n')
        avg_sentences_per_paragraph = len(sentences) / max(len(paragraphs), 1)
        
        # Korean-specific analysis
        formal_endings = sum(1 for s in sentences if s.endswith(('습니다', '됩니다', '입니다')))
        formality_ratio = formal_endings / max(len(sentences), 1)
        
        return {
            'total_sentences': len(sentences),
            'total_paragraphs': len(paragraphs),
            'avg_sentences_per_paragraph': round(avg_sentences_per_paragraph, 1),
            'connector_usage': connector_usage,
            'academic_phrase_usage': academic_phrase_usage,
            'formality_ratio': round(formality_ratio, 2),
            'writing_style': self._determine_writing_style(formality_ratio, connector_usage),
            'structure_score': self._calculate_structure_score(
                avg_sentences_per_paragraph, connector_usage, academic_phrase_usage
            )
        }
    
    def _determine_writing_style(self, formality_ratio: float, connector_usage: int) -> str:
        """Determine the writing style based on analysis"""
        if formality_ratio > 0.8 and connector_usage >= 3:
            return '학술적 (Academic)'
        elif formality_ratio > 0.6:
            return '준학술적 (Semi-academic)'
        elif formality_ratio > 0.3:
            return '격식체 (Formal)'
        else:
            return '비격식체 (Informal)'
    
    def _calculate_structure_score(self, avg_sentences: float, connectors: int, academic_phrases: int) -> float:
        """Calculate overall structure score"""
        # Ideal range: 3-5 sentences per paragraph
        sentence_score = 1.0 - abs(avg_sentences - 4) * 0.1
        connector_score = min(connectors / 5, 1.0)  # Max score at 5+ connectors
        academic_score = min(academic_phrases / 3, 1.0)  # Max score at 3+ phrases
        
        return round((sentence_score + connector_score + academic_score) / 3, 2)

class SmartRecommendations:
    """Smart recommendations for academic improvement"""
    
    def __init__(self):
        self.improvement_templates = {
            'structure': [
                "문단 구조를 더 명확하게 구성해보세요.",
                "접속어를 활용하여 문장 간 연결을 강화하세요.",
                "주제문과 뒷받침 문장의 관계를 명확히 하세요."
            ],
            'academic_tone': [
                "학술적 표현을 더 많이 사용해보세요.",
                "객관적인 어조로 서술하세요.",
                "전문 용어를 적절히 활용하세요."
            ],
            'evidence': [
                "구체적인 근거나 사례를 추가하세요.",
                "통계나 데이터를 활용해보세요.",
                "신뢰할 수 있는 출처를 인용하세요."
            ],
            'clarity': [
                "복잡한 문장을 간결하게 정리하세요.",
                "불필요한 반복을 피하세요.",
                "핵심 내용을 명확히 전달하세요."
            ]
        }
    
    def generate_improvement_suggestions(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Generate personalized improvement suggestions"""
        suggestions = []
        
        # Structure improvements
        if analysis_results.get('structure_score', 0) < 0.7:
            suggestions.extend(self.improvement_templates['structure'][:2])
        
        # Academic tone improvements
        if analysis_results.get('formality_ratio', 0) < 0.6:
            suggestions.extend(self.improvement_templates['academic_tone'][:2])
        
        # Evidence and support improvements
        if analysis_results.get('academic_phrase_usage', 0) < 2:
            suggestions.extend(self.improvement_templates['evidence'][:2])
        
        # Clarity improvements
        if analysis_results.get('avg_sentence_length', 0) > 25:
            suggestions.extend(self.improvement_templates['clarity'][:2])
        
        return suggestions[:5]  # Limit to top 5 suggestions

class ContentValidator:
    """Validate and check academic content quality"""
    
    def __init__(self):
        self.prohibited_patterns = [
            r'복사.*붙여넣기',
            r'인터넷에서.*찾은',
            r'위키피디아.*그대로',
        ]
        
        self.quality_indicators = [
            r'연구.*결과',
            r'분석.*통해',
            r'데이터.*기반',
            r'실험.*증명',
            r'이론.*뒷받침'
        ]
    
    def validate_originality(self, text: str) -> Dict[str, Any]:
        """Validate content originality"""
        prohibited_matches = sum(1 for pattern in self.prohibited_patterns 
                               if re.search(pattern, text, re.IGNORECASE))
        
        quality_matches = sum(1 for pattern in self.quality_indicators 
                            if re.search(pattern, text, re.IGNORECASE))
        
        # Simple plagiarism indicators
        repeated_phrases = self._find_repeated_phrases(text)
        
        originality_score = max(0, 1.0 - (prohibited_matches * 0.3) - (len(repeated_phrases) * 0.1))
        quality_score = min(1.0, quality_matches * 0.2)
        
        return {
            'originality_score': round(originality_score, 2),
            'quality_score': round(quality_score, 2),
            'prohibited_patterns_found': prohibited_matches,
            'quality_indicators_found': quality_matches,
            'repeated_phrases': repeated_phrases[:3],  # Show top 3
            'overall_rating': self._calculate_overall_rating(originality_score, quality_score)
        }
    
    def _find_repeated_phrases(self, text: str) -> List[str]:
        """Find potentially repeated phrases"""
        # Simple implementation - in practice would use advanced NLP
        sentences = re.split(r'[.!?]', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        repeated = []
        for i, sent1 in enumerate(sentences):
            for sent2 in sentences[i+1:]:
                similarity = self._calculate_similarity(sent1, sent2)
                if similarity > 0.8:
                    repeated.append(sent1[:50] + '...')
        
        return list(set(repeated))
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate simple text similarity"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        return len(intersection) / len(union) if union else 0
    
    def _calculate_overall_rating(self, originality: float, quality: float) -> str:
        """Calculate overall content rating"""
        combined_score = (originality + quality) / 2
        
        if combined_score >= 0.8:
            return 'A (우수)'
        elif combined_score >= 0.6:
            return 'B (양호)'
        elif combined_score >= 0.4:
            return 'C (보통)'
        else:
            return 'D (개선필요)'

class SessionManager:
    """Enhanced session management for better user experience"""
    
    def __init__(self):
        self.session_timeouts = {
            'student': timedelta(hours=4),
            'admin': timedelta(hours=8)
        }
    
    def create_session_context(self, user_id: int, user_role: str) -> Dict[str, Any]:
        """Create enhanced session context"""
        return {
            'user_id': user_id,
            'role': user_role,
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + self.session_timeouts.get(user_role, timedelta(hours=2)),
            'activity_count': 0,
            'last_activity': datetime.utcnow(),
            'preferences': {
                'language': 'ko',
                'theme': 'light',
                'ai_model_preference': 'gpt-4o'
            }
        }
    
    def is_session_valid(self, session_context: Dict[str, Any]) -> bool:
        """Check if session is still valid"""
        if not session_context:
            return False
        
        expires_at = session_context.get('expires_at')
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at)
        
        return datetime.utcnow() < expires_at
    
    def update_session_activity(self, session_context: Dict[str, Any]) -> Dict[str, Any]:
        """Update session activity"""
        session_context['last_activity'] = datetime.utcnow()
        session_context['activity_count'] += 1
        return session_context

class ExportManager:
    """Enhanced export functionality for academic data"""
    
    def __init__(self):
        self.export_formats = ['xlsx', 'csv', 'json', 'txt']
    
    def export_chat_history(self, messages: List[Dict], format_type: str = 'xlsx') -> str:
        """Export chat history in various formats"""
        if format_type == 'xlsx':
            return self._export_to_excel(messages)
        elif format_type == 'csv':
            return self._export_to_csv(messages)
        elif format_type == 'json':
            return self._export_to_json(messages)
        else:
            return self._export_to_text(messages)
    
    def _export_to_csv(self, messages: List[Dict]) -> str:
        """Export to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Headers
        writer.writerow(['시간', '역할', '모델', '내용', '신뢰도', '표절점수'])
        
        # Data
        for msg in messages:
            writer.writerow([
                msg.get('created_at', ''),
                msg.get('role', ''),
                msg.get('model_used', ''),
                msg.get('content', '')[:200] + '...' if len(msg.get('content', '')) > 200 else msg.get('content', ''),
                msg.get('reliability_score', ''),
                msg.get('plagiarism_score', '')
            ])
        
        return output.getvalue()
    
    def _export_to_json(self, messages: List[Dict]) -> str:
        """Export to JSON format"""
        return json.dumps(messages, ensure_ascii=False, indent=2)
    
    def _export_to_text(self, messages: List[Dict]) -> str:
        """Export to plain text format"""
        text_output = "POLARIS AI 채팅 히스토리\n"
        text_output += "=" * 50 + "\n\n"
        
        for msg in messages:
            text_output += f"[{msg.get('created_at', 'Unknown')}] {msg.get('role', 'Unknown').upper()}\n"
            if msg.get('model_used'):
                text_output += f"모델: {msg.get('model_used')}\n"
            text_output += f"{msg.get('content', '')}\n"
            if msg.get('reliability_score'):
                text_output += f"신뢰도: {msg.get('reliability_score'):.2f}\n"
            text_output += "-" * 30 + "\n\n"
        
        return text_output
    
    def _export_to_excel(self, messages: List[Dict]) -> str:
        """Export to Excel format (placeholder - would need openpyxl)"""
        # For now, return CSV format
        return self._export_to_csv(messages)