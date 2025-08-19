import trafilatura
import requests
from urllib.parse import urljoin, urlparse
import re
from bs4 import BeautifulSoup
import time
from typing import List, Dict, Optional

def get_website_text_content(url: str) -> str:
    """
    Extract clean text content from a website URL
    """
    try:
        # Download the webpage
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            # Fallback to requests
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            downloaded = response.text
        
        # Extract clean text content
        text = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
        
        if not text:
            # Fallback extraction using BeautifulSoup
            soup = BeautifulSoup(downloaded, 'html.parser')
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            text = soup.get_text()
        
        # Clean up the text
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text if text else "웹사이트에서 내용을 추출할 수 없습니다."
        
    except Exception as e:
        return f"웹사이트 접근 중 오류가 발생했습니다: {str(e)}"

class WebResearcher:
    """Advanced web research tools for academic purposes"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def search_academic_sources(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search for academic sources (simplified version)"""
        # Korean academic databases URLs
        search_urls = [
            f"https://scholar.google.com/scholar?q={query}",
            f"https://www.riss.kr/search/Search.do?query={query}",
            f"https://kiss.kstudy.com/thesis/thesis-view.asp?key={query}"
        ]
        
        results = []
        for url in search_urls[:3]:  # Limit to prevent overload
            try:
                response = self.session.get(url, timeout=5)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract basic information (this would be more sophisticated in production)
                title_elements = soup.find_all(['h3', 'h4', 'a'], limit=5)
                for element in title_elements:
                    if element.get_text().strip():
                        results.append({
                            'title': element.get_text().strip()[:100],
                            'url': url,
                            'source': self._get_source_name(url),
                            'reliability': self._assess_domain_reliability(url)
                        })
                        if len(results) >= max_results:
                            break
                            
            except Exception:
                continue
        
        return results
    
    def extract_key_information(self, text: str, topic: str) -> Dict:
        """Extract key information related to the topic"""
        # Simple keyword extraction (in production would use NLP)
        keywords = self._extract_keywords(text, topic)
        statistics = self._extract_statistics(text)
        dates = self._extract_dates(text)
        
        return {
            'keywords': keywords,
            'statistics': statistics,
            'dates': dates,
            'summary': self._create_summary(text, topic),
            'key_points': self._extract_key_points(text)
        }
    
    def _extract_keywords(self, text: str, topic: str) -> List[str]:
        """Extract relevant keywords from text"""
        # Convert to lowercase for analysis
        text_lower = text.lower()
        topic_lower = topic.lower()
        
        # Common Korean academic terms
        academic_terms = [
            '연구', '분석', '조사', '실험', '이론', '방법', '결과', '결론',
            '데이터', '통계', '비교', '평가', '검토', '논의', '시사점'
        ]
        
        keywords = []
        
        # Find topic-related words
        words = re.findall(r'[가-힣]{2,}', text)
        word_freq = {}
        for word in words:
            if len(word) > 1:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get most frequent words related to topic
        relevant_words = [word for word, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]]
        keywords.extend(relevant_words)
        
        # Add academic terms found in text
        for term in academic_terms:
            if term in text_lower:
                keywords.append(term)
        
        return list(set(keywords))[:15]  # Return top 15 unique keywords
    
    def _extract_statistics(self, text: str) -> List[str]:
        """Extract statistical information from text"""
        # Find numbers with percentage, currency, or units
        patterns = [
            r'\d+(?:\.\d+)?%',  # Percentages
            r'\d+(?:,\d{3})*(?:\.\d+)?원',  # Korean currency
            r'\d+(?:,\d{3})*(?:\.\d+)?\s*(?:명|개|건|회|년|월|일)',  # Korean units
            r'\d+(?:\.\d+)?\s*(?:billion|million|thousand|백만|천만|억)'  # Large numbers
        ]
        
        statistics = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            statistics.extend(matches)
        
        return statistics[:10]  # Return top 10 statistics
    
    def _extract_dates(self, text: str) -> List[str]:
        """Extract dates from text"""
        date_patterns = [
            r'\d{4}년\s*\d{1,2}월\s*\d{1,2}일',  # Korean date format
            r'\d{4}-\d{2}-\d{2}',  # ISO date format
            r'\d{4}년',  # Year only
            r'\d{1,2}월\s*\d{1,2}일'  # Month and day
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            dates.extend(matches)
        
        return list(set(dates))[:10]  # Return unique dates
    
    def _create_summary(self, text: str, topic: str) -> str:
        """Create a brief summary of the content"""
        # Simple extractive summarization
        sentences = re.split(r'[.!?]', text)
        relevant_sentences = []
        
        topic_words = topic.lower().split()
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20:  # Ignore very short sentences
                # Score sentence based on topic relevance
                score = sum(1 for word in topic_words if word in sentence.lower())
                if score > 0:
                    relevant_sentences.append((sentence, score))
        
        # Sort by relevance and take top 3
        relevant_sentences.sort(key=lambda x: x[1], reverse=True)
        summary_sentences = [s[0] for s in relevant_sentences[:3]]
        
        return ' '.join(summary_sentences) if summary_sentences else text[:200] + "..."
    
    def _extract_key_points(self, text: str) -> List[str]:
        """Extract key points from text"""
        # Look for enumerated points or bullet points
        patterns = [
            r'(?:첫째|둘째|셋째|넷째|다섯째)[,:]?\s*([^.!?]*[.!?])',
            r'(?:\d+\.\s*)([^.!?]*[.!?])',
            r'(?:•|\*|\-)\s*([^.!?]*[.!?])'
        ]
        
        key_points = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            key_points.extend(matches)
        
        # Clean up and limit
        cleaned_points = [point.strip() for point in key_points if len(point.strip()) > 10]
        return cleaned_points[:8]  # Return top 8 key points
    
    def _get_source_name(self, url: str) -> str:
        """Get human-readable source name from URL"""
        domain = urlparse(url).netloc
        source_map = {
            'scholar.google.com': 'Google Scholar',
            'riss.kr': 'RISS 학술연구정보서비스',
            'kiss.kstudy.com': 'KISS 한국학술정보',
            'wikipedia.org': 'Wikipedia',
            'naver.com': 'Naver',
            'gov.kr': '정부기관',
            'ac.kr': '학술기관',
            'edu': '교육기관'
        }
        
        for key, value in source_map.items():
            if key in domain:
                return value
        
        return domain
    
    def _assess_domain_reliability(self, url: str) -> float:
        """Assess reliability of the domain"""
        domain = urlparse(url).netloc.lower()
        
        # Highly reliable domains
        if any(suffix in domain for suffix in ['.edu', '.gov.kr', '.ac.kr']):
            return 0.9
        
        # Moderately reliable domains
        if any(suffix in domain for suffix in ['scholar.google', 'riss.kr', 'kiss.kstudy']):
            return 0.8
        
        # Wikipedia and similar
        if 'wikipedia' in domain:
            return 0.7
        
        # News sites
        if any(suffix in domain for suffix in ['news', 'yonhap', 'chosun', 'joins']):
            return 0.6
        
        # Default reliability
        return 0.5

def batch_scrape_urls(urls: List[str], delay: float = 1.0) -> Dict[str, str]:
    """Scrape multiple URLs with delay to be respectful to servers"""
    results = {}
    
    for url in urls:
        try:
            content = get_website_text_content(url)
            results[url] = content
            time.sleep(delay)  # Be respectful to servers
        except Exception as e:
            results[url] = f"Error scraping {url}: {str(e)}"
    
    return results
