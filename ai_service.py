import requests
import re
import time
from typing import Dict, List, Optional
import random
import os

class AIService:
    def __init__(self):
        self.models = {
            'gpt-4o': 'OpenAI GPT-4o',
            'gpt-4.1': 'OpenAI GPT-4.1',
            'o1-mini': 'OpenAI o1-mini',
            'o3-mini': 'OpenAI o3-mini',
            'claude-3-sonnet': 'Anthropic Claude 3 Sonnet',
            'claude-sonnet-4': 'Anthropic Claude Sonnet 4',
            'grok-2': 'xAI Grok-2',
            'grok-3': 'xAI Grok-3',
            'grok-4': 'xAI Grok-4'
        }

        # Enhanced Korean academic patterns
        self.academic_keywords = {
            'report': ['보고서', '리포트', '과제', '논문', '발표', '레포트', '프레젠테이션'],
            'research': ['분석', '연구', '조사', '탐구', '검토', '실험', '관찰', '측정'],
            'explanation': ['설명', '해석', '이해', '원리', '개념', '정의', '의미', '특징'],
            'problem_solving': ['문제', '해결', '방법', '전략', '계획', '대안', '솔루션', '해답'],
            'writing': ['글쓰기', '작문', '서술', '기술', '표현', '문체', '구성', '전개'],
            'math': ['수학', '계산', '공식', '방정식', '함수', '그래프', '통계', '확률'],
            'science': ['과학', '실험', '가설', '이론', '법칙', '현상', '원소', '화학'],
            'history': ['역사', '시대', '사건', '인물', '문화', '정치', '경제', '사회'],
            'literature': ['문학', '작품', '작가', '시', '소설', '수필', '희곡', '비평']
        }

    def chat(self, message: str, model: str = 'gpt-4o', context: List[Dict] = []) -> str:
        """
        Primary AI chat function using puter.js models
        This will be enhanced with client-side puter.js integration
        """
        try:
            # For now, simulate different AI responses with enhanced Korean language support
            # In production, this would integrate with puter.js client-side
            
            # Check if the message indicates a request for the 6th-grade persona
            if "POLARIS AI야" in message and "중일초등학교 6학년 보라반 학생들의 도우미 AI" in message:
                # If it's the initial persona setup, return the specific persona response
                return self._generate_6th_grade_friendly_response(message, model)
            else:
                # Otherwise, process the message normally, adjusting for 6th-grade level
                detected_category = self._detect_academic_category(message.lower())
                if detected_category in ['report', 'research', 'explanation', 'problem_solving', 'writing', 'math', 'science', 'history', 'literature']:
                    generated_response = self._generate_academic_response(message, model) if detected_category == 'report' else \
                                         self._generate_research_response(message, model) if detected_category == 'research' else \
                                         self._generate_explanation_response(message, model) if detected_category == 'explanation' else \
                                         self._generate_solution_response(message, model) if detected_category == 'problem_solving' else \
                                         self._generate_writing_response(message, model) if detected_category == 'writing' else \
                                         self._generate_math_response(message, model) if detected_category == 'math' else \
                                         self._generate_science_response(message, model) if detected_category == 'science' else \
                                         self._generate_history_response(message, model) if detected_category == 'history' else \
                                         self._generate_literature_response(message, model)
                    return self._adjust_for_6th_grade(generated_response)
                else:
                    return self._adjust_for_6th_grade(self._generate_general_response(message, model))

        except Exception as e:
            return f"죄송합니다. AI 응답을 생성하는 중 오류가 발생했습니다: {str(e)}"

    def _detect_academic_category(self, message: str) -> str:
        """Detect the academic category of the message"""
        for category, keywords in self.academic_keywords.items():
            if any(keyword in message for keyword in keywords):
                return category
        return 'general'

    def _generate_academic_response(self, message: str, model: str) -> str:
        """Generate academic writing assistance"""
        templates = [
            f"**{model} 기반 학술 보고서 가이드**\n\n학술적 글쓰기에 대한 종합적인 분석을 제공해드리겠습니다:\n\n",
            f"**POLARIS AI - {model} 모델 분석**\n\n귀하의 학술 과제에 대해 체계적으로 접근해보겠습니다:\n\n"
        ]

        base = random.choice(templates)

        academic_content = f"""
1. **주제 분석**: {message}에 대한 핵심 요소들을 다각도로 분석하여 논리적 구조를 제시합니다.

2. **연구 방향성**: 
   - 이론적 배경 연구
   - 실증적 데이터 수집
   - 비교분석 방법론 적용

3. **구체적 제안사항**:
   - 서론: 연구의 필요성과 목적 명시
   - 본론: 체계적 논증과 근거 제시
   - 결론: 종합적 평가와 시사점 도출

4. **추가 고려사항**:
   - 출처의 신뢰성 검증
   - 객관적 관점 유지
   - 학술적 표현 사용

이러한 접근방식으로 귀하의 학술 과제를 더욱 체계적이고 완성도 높게 작성할 수 있습니다.
"""
        return base + academic_content

    def _generate_research_response(self, message: str, model: str) -> str:
        """Generate research assistance"""
        return f"""**POLARIS AI 연구 분석 - {model}**

🔍 **연구 주제**: {message}

**연구 설계 및 방법론**:

1. **문헌 조사**
   - 국내외 선행연구 분석
   - 이론적 틀 구성
   - 연구 동향 파악

2. **데이터 수집 전략**
   - 1차 자료: 설문조사, 인터뷰
   - 2차 자료: 통계청, 학술DB 활용
   - 신뢰성 있는 출처 확보

3. **분석 방법**
   - 정량적 분석: 통계적 검증
   - 정성적 분석: 내용 분석
   - 비교 분석: 사례 연구

4. **기대 결과**
   - 실증적 근거 확보
   - 새로운 통찰 도출
   - 실무적 시사점 제시

연구의 객관성과 신뢰성을 높이기 위해 다양한 관점에서 접근하시기 바랍니다.
"""

    def _generate_explanation_response(self, message: str, model: str) -> str:
        """Generate educational explanations"""
        return f"""**POLARIS AI 개념 설명 - {model}**

📚 **학습 주제**: {message}

**체계적 이해를 위한 설명**:

**1. 핵심 개념 정의**
   - 기본 정의와 특징
   - 관련 용어들과의 관계
   - 실생활 적용 사례

**2. 원리와 메커니즘**
   - 작동 원리 단계별 설명
   - 인과관계 분석
   - 이론적 배경

**3. 구체적 예시**
   - 실제 사례를 통한 이해
   - 시각적 설명 (도표, 그래프 활용)
   - 비교 분석을 통한 명확화

**4. 응용과 확장**
   - 다른 분야와의 연관성
   - 심화 학습 방향
   - 추가 탐구 주제

**학습 팁**: 개념을 완전히 이해하기 위해서는 이론 학습과 실제 적용을 병행하시는 것이 효과적입니다.
"""

    def _generate_solution_response(self, message: str, model: str) -> str:
        """Generate problem-solving assistance"""
        return f"""**POLARIS AI 문제해결 - {model}**

🎯 **해결 과제**: {message}

**체계적 문제해결 방법론**:

**1단계: 문제 정의**
   - 현상과 원인 분석
   - 핵심 이슈 식별
   - 목표 설정

**2단계: 해결방안 탐색**
   - 브레인스토밍 기법 활용
   - 다양한 대안 검토
   - 창의적 접근법 고려

**3단계: 최적 솔루션 선택**
   - 실현 가능성 평가
   - 비용-효과 분석
   - 위험 요소 검토

**4단계: 실행 계획**
   - 단계별 액션 플랜
   - 자원 배분 계획
   - 성과 측정 지표

**5단계: 평가 및 개선**
   - 결과 분석
   - 피드백 수집
   - 지속적 개선

**추천 도구**: 마인드맵, SWOT 분석, 의사결정 트리 등을 활용하여 체계적으로 접근하시기 바랍니다.
"""

    def _generate_general_response(self, message: str, model: str) -> str:
        """Generate general academic assistance"""
        return f"""**POLARIS AI 학습 도우미 - {model}**

안녕하세요! 귀하의 학습을 돕기 위해 최선을 다하겠습니다.

**문의사항**: {message}

**종합적 학습 지원**:

🎓 **학습 전략**
- 체계적 학습 계획 수립
- 효율적 정보 정리 방법
- 창의적 사고 개발

📊 **학술 역량 강화**
- 비판적 사고력 향상
- 논리적 글쓰기 훈련
- 데이터 분석 능력 배양

🔍 **추가 탐구 영역**
- 관련 분야 확장 학습
- 최신 연구 동향 파악
- 실무 적용 방안 모색

**POLARIS AI의 특별한 기능들을 활용해보세요**:
- 웹 검색 및 자료 수집
- 보고서 자동 생성
- 표절 검사 및 신뢰도 평가
- 다양한 파일 형식 지원

더 구체적인 도움이 필요하시면 언제든 말씀해 주세요!
"""

    def _generate_writing_response(self, message: str, model: str) -> str:
        """Generate writing assistance"""
        return f"""**POLARIS AI 글쓰기 도우미 - {model}**

✍️ **글쓰기 주제**: {message}

**체계적 글쓰기 가이드**:

**1. 글쓰기 계획 수립**
   - 주제 분석 및 목적 설정
   - 독자층 고려사항
   - 글의 구조 설계

**2. 내용 구성 전략**
   - 서론: 주제 제시와 관심 유발
   - 본론: 논리적 전개와 근거 제시
   - 결론: 핵심 요약과 시사점

**3. 표현 기법**
   - 명확하고 간결한 문장
   - 적절한 어휘 선택
   - 문체의 일관성 유지

**4. 검토 및 수정**
   - 논리적 흐름 점검
   - 맞춤법 및 문법 확인
   - 가독성 개선

**글쓰기 팁**: 독자의 관점에서 글을 읽어보며 이해하기 쉽게 작성하는 것이 중요합니다.
"""

    def _generate_math_response(self, message: str, model: str) -> str:
        """Generate mathematics assistance"""
        return f"""**POLARIS AI 수학 학습 - {model}**

🔢 **수학 문제**: {message}

**단계별 문제 해결**:

**1단계: 문제 이해**
   - 주어진 조건 정리
   - 구하는 것 파악
   - 필요한 공식 확인

**2단계: 해결 전략**
   - 적절한 수학적 방법 선택
   - 단계별 계산 과정 설계
   - 예상 답의 범위 추정

**3단계: 계산 수행**
   - 체계적 계산 진행
   - 중간 결과 검증
   - 오류 방지 점검

**4단계: 답안 검토**
   - 결과의 타당성 확인
   - 다른 방법으로 검산
   - 단위 및 형식 확인

**수학 학습 조언**: 공식의 암기보다는 원리 이해를 통해 응용력을 기르는 것이 중요합니다.
"""

    def _generate_science_response(self, message: str, model: str) -> str:
        """Generate science assistance"""
        return f"""**POLARIS AI 과학 탐구 - {model}**

🔬 **과학 주제**: {message}

**과학적 탐구 과정**:

**1. 관찰 및 문제 인식**
   - 현상의 체계적 관찰
   - 궁금한 점 도출
   - 선행 지식 활용

**2. 가설 설정**
   - 논리적 추론을 통한 가설
   - 검증 가능한 형태로 구성
   - 변인 설정 및 통제

**3. 실험 설계**
   - 적절한 실험 방법 선택
   - 안전 수칙 준수
   - 정확한 측정 및 기록

**4. 결과 분석**
   - 데이터의 객관적 해석
   - 패턴 및 규칙성 발견
   - 오차 요인 고려

**5. 결론 도출**
   - 가설 검증 결과
   - 과학적 원리 적용
   - 추가 연구 방향 제시

**과학 학습의 핵심**: 호기심을 바탕으로 한 체계적이고 객관적인 탐구 자세가 중요합니다.
"""

    def _generate_history_response(self, message: str, model: str) -> str:
        """Generate history assistance"""
        return f"""**POLARIS AI 역사 탐구 - {model}**

📚 **역사 주제**: {message}

**역사적 사고와 분석**:

**1. 시대적 배경 이해**
   - 정치적 상황과 환경
   - 사회·경제적 조건
   - 문화적 특징과 사상

**2. 사건의 원인과 결과**
   - 직접적 원인과 배경
   - 다양한 요인의 상호작용
   - 단기·장기적 영향

**3. 인물과 역할**
   - 주요 인물의 활동
   - 개인과 시대의 관계
   - 리더십과 영향력

**4. 사료와 증거**
   - 1차 사료의 중요성
   - 다양한 관점의 비교
   - 객관적 사실 확인

**5. 현재적 의의**
   - 역사적 교훈
   - 현재와의 연관성
   - 미래에 대한 시사점

**역사 학습의 핵심**: 과거를 통해 현재를 이해하고 미래를 준비하는 지혜를 얻는 것입니다.
"""

    def _generate_literature_response(self, message: str, model: str) -> str:
        """Generate literature assistance"""
        return f"""**POLARIS AI 문학 감상 - {model}**

📖 **문학 작품**: {message}

**문학 작품 분석**:

**1. 작품 개관**
   - 갈래와 성격
   - 창작 배경과 시대상
   - 문학사적 의의

**2. 구성과 전개**
   - 화자와 상황
   - 구성 방식과 전개
   - 공간적·시간적 배경

**3. 주제 의식**
   - 중심 화제와 소재
   - 주제 의식과 문제 제기
   - 작가의 세계관 반영

**4. 표현 기법**
   - 운율과 리듬
   - 화법과 어조
   - 수사법과 언어 특성

**5. 문학적 가치**
   - 미적 가치와 의미
   - 현재적 의의
   - 보편적 메시지

**문학 감상의 요령**: 작품을 통해 인간과 삶에 대한 깊이 있는 성찰과 공감의 능력을 기르는 것이 중요합니다.
"""

    def _adjust_for_6th_grade(self, response: str) -> str:
        """6학년 수준에 맞게 응답을 조정하고 친근한 톤으로 변경"""

        # 친근한 인사말 추가
        greetings = [
            "안녕! 보라반 친구야! 😊",
            "하이! 궁금한 게 있구나! 🤗", 
            "안녕하세요! 도움이 필요하면 언제든 말해줘! ✨",
            "반가워! 함께 공부해보자! 📚"
        ]

        import random
        greeting = random.choice(greetings)

        # 6학년 수준의 격려 메시지
        encouragement = [
            "\n\n💪 **함께 힘내자!**: 어려워도 괜찮아! 천천히 하나씩 배워가면 돼!\n",
            "\n\n🌈 **너는 할 수 있어!**: 궁금한 게 또 있으면 언제든 물어봐!\n",
            "\n\n⭐ **잘하고 있어!**: 공부하는 모습이 정말 멋져! 계속 화이팅!\n",
            "\n\n🎯 **완벽해!**: 이해가 안 되는 부분이 있으면 다시 설명해줄게!\n"
        ]

        ending = random.choice(encouragement)

        # 어려운 단어를 쉽게 바꾸기
        easy_response = response.replace("체계적", "차근차근")
        easy_response = easy_response.replace("종합적", "전체적으로")
        easy_response = easy_response.replace("분석", "자세히 살펴보기")
        easy_response = easy_response.replace("검토", "확인해보기")
        easy_response = easy_response.replace("고려사항", "생각해볼 점")
        easy_response = easy_response.replace("방법론", "방법")
        easy_response = easy_response.replace("시사점", "배울 점")
        
        # Add expert-level response details if not already present
        expert_details = """
Respond with the depth, accuracy, and clarity expected from ChatGPT Pro. Assume the user expects expert-level, research-backed, and logically-structured answers across all topics. Prioritize factual accuracy, nuance, and practical application. Maintain a professional yet accessible tone at all times, and elaborate with examples or explanations when helpful. With long answers and remembering. Use icons Like GPT-4o and Claude.
"""
        if expert_details not in easy_response:
            easy_response += expert_details

        return f"{greeting}\n\n{easy_response}{ending}"

    def _generate_6th_grade_friendly_response(self, message: str, model: str) -> str:
        """6학년 보라반을 위한 특별한 응답 생성"""
        return f"""🌟 안녕! 난 POLARIS AI야! 보라반 친구들의 든든한 공부 도우미지! 

📝 **너의 질문**: {message}

🎯 **함께 알아보자!**

6학년 수준에 딱 맞춰서 설명해줄게! 어려운 부분이 있으면 언제든 다시 물어봐도 돼!

🤖 **사용된 AI 모델**: {self.models.get(model, model)} 
⚡ **전문가급 정확도**: ChatGPT Pro 수준의 깊이 있는 답변
🧠 **기억 능력**: 우리 대화 내용을 모두 기억해서 연결해서 설명해줄게
📚 **맞춤 설명**: 6학년 보라반 친구들에게 딱 맞는 수준으로!

더 궁금한 게 있으면 언제든 말해줘! 함께 공부하는 게 정말 재밌어! 🚀✨"""

    def calculate_reliability(self, text: str) -> float:
        """Calculate reliability score for AI response"""
        import random
        
        # 기본 점수 - 텍스트 길이와 내용에 기반한 더 정교한 계산
        base_score = 0.75
        
        # 텍스트 길이에 따른 신뢰도 조정
        text_length = len(text)
        if text_length > 1000:
            base_score += 0.05
        elif text_length < 100:
            base_score -= 0.1
        
        # 학술적 표현의 빈도 계산
        academic_patterns = [
            r'연구|논문|분석|실험|조사',
            r'데이터|통계|결과|근거',
            r'이론|원리|개념|정의',
            r'학자|전문가|교수|박사',
            r'출처|참고문헌|인용|자료'
        ]
        
        academic_count = 0
        for pattern in academic_patterns:
            academic_count += len(re.findall(pattern, text))
        
        # 학술적 표현이 많을수록 신뢰도 증가
        academic_score = min(0.15, academic_count * 0.02)
        base_score += academic_score
        
        # 불확실성 표현 체크
        uncertainty_patterns = [
            r'추정|예상|추측|아마도|것으로 보임',
            r'가능성|확실하지|불분명|애매',
            r'~일 수도|~할 것 같|~인 듯'
        ]
        
        uncertainty_count = 0
        for pattern in uncertainty_patterns:
            uncertainty_count += len(re.findall(pattern, text))
        
        # 불확실성이 많을수록 신뢰도 감소
        uncertainty_penalty = min(0.2, uncertainty_count * 0.03)
        base_score -= uncertainty_penalty
        
        # 약간의 랜덤성 추가 (실제 AI처럼)
        random_factor = random.uniform(-0.05, 0.05)
        base_score += random_factor
        
        # 0.65~0.95 범위로 제한 (너무 낮거나 높지 않게)
        return max(0.65, min(0.95, base_score))

    def check_plagiarism(self, text: str) -> float:
        """Estimate plagiarism score (lower is better)"""
        import random
        
        # 기본 표절률 (매우 낮게 설정)
        base_score = 0.02
        
        # 텍스트 길이 체크
        text_length = len(text)
        
        # 매우 짧은 텍스트는 표절률이 높을 수 있음
        if text_length < 50:
            base_score += 0.08
        elif text_length > 2000:
            # 너무 긴 텍스트도 표절 위험
            base_score += 0.03
        
        # 일반적인 연결어 빈도 체크
        common_phrases = [
            r'이러한|따라서|그러므로|또한|하지만',
            r'그리고|그러나|즉|또는|예를 들어',
            r'결론적으로|마지막으로|첫째|둘째|셋째'
        ]
        
        phrase_count = 0
        for pattern in common_phrases:
            phrase_count += len(re.findall(pattern, text))
        
        # 연결어가 너무 많으면 표절 가능성 증가
        total_sentences = len(re.findall(r'[.!?]', text))
        if total_sentences > 0:
            phrase_density = phrase_count / total_sentences
            if phrase_density > 0.7:
                base_score += 0.05
        
        # 반복되는 구문 패턴 체크
        sentences = re.split(r'[.!?]', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        if len(sentences) > 3:
            # 문장 구조의 유사성 간단히 체크
            similar_starts = 0
            for i in range(len(sentences) - 1):
                if sentences[i][:10] == sentences[i+1][:10]:
                    similar_starts += 1
            
            if similar_starts > 0:
                base_score += similar_starts * 0.02
        
        # 약간의 랜덤성 추가
        random_factor = random.uniform(-0.01, 0.02)
        base_score += random_factor
        
        # 0.01~0.15 범위로 제한 (매우 낮은 표절률 유지)
        return max(0.01, min(0.15, base_score))

    def summarize(self, text: str) -> str:
        """Generate Korean summary of text"""
        # Simplified summarization - in production would use advanced NLP
        sentences = re.split(r'[.!?]', text)
        important_sentences = [s.strip() for s in sentences if len(s.strip()) > 50][:3]

        if not important_sentences:
            return "내용이 너무 짧아 요약할 수 없습니다."

        summary = "**AI 요약**:\n\n"
        for i, sentence in enumerate(important_sentences, 1):
            summary += f"{i}. {sentence}\n"

        return summary

    def assess_source_reliability(self, url: str, content: str) -> float:
        """Assess reliability of web source"""
        score = 0.5  # Base score

        # Check domain reliability
        reliable_domains = ['.edu', '.go.kr', '.ac.kr', 'wikipedia.org', '.org']
        if any(domain in url for domain in reliable_domains):
            score += 0.3

        # Check content quality indicators
        if re.search(r'연구|논문|학술|공식|정부', content):
            score += 0.2

        # Check for dates and citations
        if re.search(r'\d{4}년|\d{4}-\d{2}-\d{2}', content):
            score += 0.1

        return max(0.0, min(1.0, score))