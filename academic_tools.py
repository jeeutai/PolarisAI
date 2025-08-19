
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import csv
import io
from docx import Document
from docx.shared import Inches
import re
import json

class AcademicTools:
    def __init__(self):
        # Korean academic writing patterns
        self.korean_patterns = {
            'formal_endings': ['습니다', '였습니다', '있습니다', '됩니다', '입니다'],
            'academic_connectors': ['따라서', '그러므로', '또한', '더욱이', '한편', '그러나', '하지만'],
            'research_terms': ['연구', '분석', '검토', '고찰', '논의', '평가', '조사', '탐구']
        }
        
        # Initialize templates after methods are defined
        self.templates = {
            'report': self._get_report_template(),
            'presentation': self._get_presentation_template(),
            'research': self._get_research_template(),
            'thesis': self._get_thesis_template(),
            'experiment': self._get_experiment_template(),
            'literature_review': self._get_literature_review_template()
        }
    
    def _get_report_template(self) -> str:
        """Get basic report template"""
        return """
        # 보고서 구조
        
        ## 1. 표지
        ## 2. 목차
        ## 3. 서론
        ## 4. 본론
        ## 5. 결론
        ## 6. 참고문헌
        """
    
    def _get_presentation_template(self) -> str:
        """Get presentation template"""
        return """
        # 프레젠테이션 구조
        
        ## 1. 제목 슬라이드
        ## 2. 개요
        ## 3. 내용 슬라이드
        ## 4. 결론
        ## 5. 질의응답
        """
    
    def _get_research_template(self) -> str:
        """Get research template"""
        return """
        # 연구 보고서 구조
        
        ## 1. 연구 배경
        ## 2. 연구 방법
        ## 3. 연구 결과
        ## 4. 논의
        ## 5. 결론
        """
    
    def _get_thesis_template(self) -> str:
        return """
        # 학위논문 구조
        
        ## 1. 표지
        ## 2. 국문 초록
        ## 3. 영문 초록
        ## 4. 목차
        ## 5. 표 목차
        ## 6. 그림 목차
        ## 7. 서론
        ## 8. 이론적 배경
        ## 9. 연구 방법
        ## 10. 연구 결과
        ## 11. 논의
        ## 12. 결론
        ## 13. 참고문헌
        ## 14. 부록
        """
    
    def _get_experiment_template(self) -> str:
        return """
        # 실험 보고서
        
        ## 1. 실험 제목
        ## 2. 실험 목적
        ## 3. 실험 재료 및 방법
        ## 4. 실험 결과
        ## 5. 결과 분석
        ## 6. 결론
        ## 7. 참고문헌
        """
    
    def _get_literature_review_template(self) -> str:
        return """
        # 문헌 고찰
        
        ## 1. 서론
        ## 2. 문헌 검색 전략
        ## 3. 선행 연구 분석
        ## 4. 연구 동향
        ## 5. 연구 공백 및 한계
        ## 6. 결론 및 제언
        """
    
    def generate_report(self, topic: str, content: str, format_type: str = 'html', style: str = 'academic') -> str:
        """Generate academic report in specified format and style"""
        if format_type == 'html':
            return self._generate_html_report(topic, content, style)
        elif format_type == 'pdf':
            return self._generate_pdf_report(topic, content, style)
        elif format_type == 'docx':
            return self._generate_docx_report(topic, content, style)
        elif format_type == 'markdown':
            return self._generate_markdown_report(topic, content, style)
        else:
            return self._generate_text_report(topic, content, style)
    
    def _generate_html_report(self, topic: str, content: str, style: str = 'academic') -> str:
        """Generate HTML report with enhanced styling"""
        
        # Style-specific CSS
        style_css = {
            'academic': {
                'primary_color': '#0066cc',
                'secondary_color': '#f0f8ff',
                'font_family': "'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif"
            },
            'modern': {
                'primary_color': '#6c5ce7',
                'secondary_color': '#a29bfe',
                'font_family': "'Inter', -apple-system, BlinkMacSystemFont, sans-serif"
            },
            'professional': {
                'primary_color': '#2d3436',
                'secondary_color': '#636e72',
                'font_family': "'Times New Roman', serif"
            }
        }
        
        current_style = style_css.get(style, style_css['academic'])
        
        html_template = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{topic} - POLARIS AI 생성 보고서</title>
    <style>
        :root {{
            --primary-color: {current_style['primary_color']};
            --secondary-color: {current_style['secondary_color']};
            --font-family: {current_style['font_family']};
        }}
        
        body {{
            font-family: var(--font-family);
            line-height: 1.8;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
            color: #333;
            background: #fff;
        }}
        
        .report-header {{
            text-align: center;
            border-bottom: 3px solid var(--primary-color);
            padding-bottom: 30px;
            margin-bottom: 50px;
        }}
        
        .report-title {{
            font-size: 32px;
            font-weight: bold;
            color: var(--primary-color);
            margin-bottom: 15px;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section-title {{
            font-size: 24px;
            font-weight: bold;
            color: var(--primary-color);
            border-left: 6px solid var(--primary-color);
            padding-left: 20px;
            margin-bottom: 25px;
        }}
        
        .content {{
            text-align: justify;
            margin-bottom: 25px;
            text-indent: 1.5em;
        }}
    </style>
</head>
<body>
    <div class="report-header">
        <div class="report-title">{topic}</div>
        <div class="report-subtitle">POLARIS AI 학술 보고서</div>
        <p>생성일: {datetime.now().strftime('%Y년 %m월 %d일')}</p>
    </div>
    
    <div class="section">
        <div class="section-title">서론</div>
        <div class="content">
            본 보고서는 "{topic}"에 대한 종합적이고 체계적인 분석을 목적으로 작성되었습니다.
        </div>
    </div>
    
    <div class="section">
        <div class="section-title">본론</div>
        <div class="content">
            {content}
        </div>
    </div>
    
    <div class="section">
        <div class="section-title">결론</div>
        <div class="content">
            이상의 분석을 통해 중요한 시사점들을 도출할 수 있었습니다.
        </div>
    </div>
</body>
</html>
        """
        return html_template
    
    def _generate_markdown_report(self, topic: str, content: str, style: str) -> str:
        """Generate Markdown report"""
        return f"""
# {topic}

**생성일:** {datetime.now().strftime('%Y년 %m월 %d일')}  
**생성:** POLARIS AI 학술 도구

## 서론

본 보고서는 "{topic}"에 대한 종합적인 분석을 목적으로 작성되었습니다.

## 본론

{content}

## 결론

이상의 분석을 통해 다음과 같은 결론을 도출할 수 있습니다.

---
*Generated by POLARIS AI Academic Tools*
        """
    
    def _generate_pdf_report(self, topic: str, content: str, style: str) -> str:
        """Generate PDF report (placeholder)"""
        return f"PDF Report: {topic}\n\n{content}"
    
    def _generate_docx_report(self, topic: str, content: str, style: str) -> str:
        """Generate DOCX report (placeholder)"""
        return f"DOCX Report: {topic}\n\n{content}"
    
    def _generate_text_report(self, topic: str, content: str, style: str) -> str:
        """Generate text report"""
        return f"{topic}\n{'='*len(topic)}\n\n{content}"
    
    def analyze_writing_quality(self, text: str) -> dict:
        """Enhanced writing quality analysis"""
        # Basic analysis
        words = text.split()
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        # Korean-specific analysis
        korean_analysis = self._analyze_korean_writing(text)
        
        analysis = {
            'word_count': len(words),
            'sentence_count': len(sentences),
            'avg_sentence_length': len(words) / max(len(sentences), 1),
            'character_count': len(text),
            'paragraph_count': len([p for p in text.split('\n\n') if p.strip()])
        }
        
        analysis.update(korean_analysis)
        return analysis
    
    def _analyze_korean_writing(self, text: str) -> dict:
        """Analyze Korean writing specifically"""
        # Formal ending analysis
        formal_endings = sum(1 for ending in self.korean_patterns['formal_endings'] if ending in text)
        total_sentences = len([s for s in text.split('.') if s.strip()])
        formality_ratio = formal_endings / max(total_sentences, 1) * 100
        
        # Academic connector analysis
        connectors = sum(1 for conn in self.korean_patterns['academic_connectors'] if conn in text)
        connector_ratio = connectors / max(len(text.split()), 1) * 100
        
        # Research term density
        research_terms = sum(1 for term in self.korean_patterns['research_terms'] if term in text)
        research_density = research_terms / max(len(text.split()), 1) * 100
        
        return {
            'formality_ratio': round(formality_ratio, 2),
            'connector_usage': round(connector_ratio, 2),
            'research_density': round(research_density, 2),
            'korean_writing_grade': self._get_korean_writing_grade(formality_ratio, connector_ratio, research_density)
        }
    
    def _get_korean_writing_grade(self, formality: float, connectors: float, research: float) -> str:
        """Grade Korean academic writing"""
        total_score = (formality + connectors * 5 + research * 3) / 3
        
        if total_score >= 15:
            return 'A+ (매우 우수한 학술 문체)'
        elif total_score >= 12:
            return 'A (우수한 학술 문체)'
        elif total_score >= 9:
            return 'B+ (양호한 학술 문체)'
        elif total_score >= 6:
            return 'B (보통의 학술 문체)'
        else:
            return 'C (학술 문체 개선 필요)'
    
    def create_advanced_presentation(self, topic: str, content: str, slide_count: int = 12) -> dict:
        """Create advanced presentation with detailed slides"""
        slides = []
        
        # Title slide
        slides.append({
            "title": "제목 슬라이드",
            "content": f"<h1>{topic}</h1><p>생성일: {datetime.now().strftime('%Y년 %m월 %d일')}</p>",
            "layout": "title"
        })
        
        # Content slides
        content_sections = content.split('\n\n')[:slide_count-2]
        for i, section in enumerate(content_sections, 1):
            if section.strip():
                slides.append({
                    "title": f"내용 {i}",
                    "content": f"<h2>주요 내용</h2><p>{section.strip()}</p>",
                    "layout": "content"
                })
        
        # Conclusion slide
        slides.append({
            "title": "결론",
            "content": "<h2>결론</h2><p>이상의 분석을 통해 중요한 시사점들을 도출할 수 있었습니다.</p>",
            "layout": "content"
        })
        
        return {
            "title": topic,
            "total_slides": len(slides),
            "slides": slides,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def create_mind_map_data(self, topic: str, content: str) -> dict:
        """Create mind map data structure"""
        main_topics = content.split('\n\n')[:6]  # Max 6 main branches
        
        mind_map = {
            "central_topic": topic,
            "branches": []
        }
        
        branch_titles = [
            "이론적 배경", "연구 방법", "주요 분석", 
            "핵심 결과", "시사점", "향후 과제"
        ]
        
        for i, (title, section) in enumerate(zip(branch_titles, main_topics)):
            if section.strip():
                key_points = self._extract_key_points(section.strip())
                mind_map["branches"].append({
                    "title": title,
                    "color": self._get_branch_color(i),
                    "sub_branches": key_points[:4]
                })
        
        return mind_map
    
    def _extract_key_points(self, text: str) -> list:
        """Extract key points from text"""
        sentences = text.split('. ')
        key_points = []
        
        for sentence in sentences[:4]:
            if len(sentence.strip()) > 10:
                shortened = sentence.strip()[:50] + '...' if len(sentence.strip()) > 50 else sentence.strip()
                key_points.append(shortened)
        
        return key_points
    
    def _get_branch_color(self, index: int) -> str:
        """Get color for mind map branch"""
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]
        return colors[index % len(colors)]
    
    def create_research_proposal(self, topic: str, background: str) -> str:
        """Create a formal research proposal"""
        return f"""
# 연구계획서

## 1. 연구 제목
{topic}

## 2. 연구의 필요성 및 목적
### 2.1 연구 배경
{background}

### 2.2 연구 목적
본 연구는 다음과 같은 목적을 달성하고자 합니다:
- 이론적 틀 구축 및 검증
- 실증적 분석을 통한 가설 검정
- 정책적 시사점 도출

## 3. 연구 방법
### 3.1 연구 설계
- 연구 유형: 혼합 연구법(Mixed Methods)
- 연구 기간: 6개월
- 연구 대상: 관련 이해관계자

### 3.2 자료 수집 방법
- 문헌 연구
- 설문 조사
- 심층 면접
- 사례 연구

## 4. 기대 효과
- 학술적 기여
- 실무적 활용
- 정책 개발 지원

생성일: {datetime.now().strftime('%Y년 %m월 %d일')}
생성: POLARIS AI 학술 도구
        """
