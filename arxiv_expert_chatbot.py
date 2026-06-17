"""
arXiv Scientific Papers Expert Chatbot
Combines fetching, indexing, summarization, and explanation
"""

import os
from typing import Dict, List
from dotenv import load_dotenv

from arxiv_fetcher import arXivFetcher
from paper_indexer import PaperIndexer
from paper_summarizer import PaperSummarizer

load_dotenv()


class arXivExpertChatbot:
    """
    Expert chatbot for scientific papers
    Can search, summarize, explain, and discuss papers
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize expert chatbot
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError("❌ GEMINI_API_KEY not found!")
        
        # Initialize components
        self.fetcher = arXivFetcher()
        self.indexer = PaperIndexer()
        self.summarizer = PaperSummarizer(self.api_key)
        
        # State
        self.loaded_papers = []
        self.current_paper = None
        self.conversation_history = []
        self.search_history = []
        
        print("✅ arXiv Expert Chatbot initialized")
    
    def load_papers(self, category: str = "cs", max_results: int = 50) -> List[Dict]:
        """
        Load papers from arXiv
        
        Args:
            category: Paper category
            max_results: Number of papers to load
            
        Returns:
            List of loaded papers
        """
        print(f"\n📚 Loading {max_results} papers from arXiv...")
        
        papers = self.fetcher.fetch_papers(category=category, max_results=max_results)
        
        if papers:
            self.loaded_papers = papers
            self.indexer.add_papers(papers)
            print(f"   ✅ Loaded and indexed {len(papers)} papers")
        
        return papers
    
    def search_papers(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for papers
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of matching papers
        """
        print(f"\n🔍 Searching for: '{query}'")
        
        # Try semantic search first
        if self.loaded_papers:
            results = self.indexer.search_papers(query, top_k)
            if results:
                self.search_history.append(query)
                return results
        
        # Fallback to arXiv search
        print("   Searching arXiv API...")
        results = self.fetcher.search_papers(query, max_results=top_k)
        
        if results:
            self.indexer.add_papers(results)
            self.search_history.append(query)
        
        return results
    
    def select_paper(self, arxiv_id: str) -> Dict:
        """
        Select a paper for detailed discussion
        
        Args:
            arxiv_id: arXiv ID
            
        Returns:
            Paper dictionary
        """
        print(f"\n📄 Selecting paper: {arxiv_id}")
        
        # Find in loaded papers
        paper = self.indexer.get_paper_by_id(arxiv_id)
        
        if paper:
            self.current_paper = paper
            print(f"   ✅ Selected: {paper['title'][:60]}...")
            return paper
        
        # Fetch from arXiv
        paper = self.fetcher.get_paper_details(arxiv_id)
        if paper:
            self.current_paper = paper
            return paper
        
        return None
    
    def get_summary(self, paper: Dict = None) -> str:
        """
        Get summary of a paper
        
        Args:
            paper: Paper dictionary (uses current if None)
            
        Returns:
            Summary text
        """
        paper = paper or self.current_paper
        
        if not paper:
            return "❌ No paper selected"
        
        summary = self.summarizer.summarize_paper(paper)
        
        self.conversation_history.append({
            'type': 'summary',
            'paper_id': paper['arxiv_id'],
            'content': summary
        })
        
        return summary
    
    def explain_concept(self, concept: str) -> str:
        """
        Explain a concept
        
        Args:
            concept: Concept to explain
            
        Returns:
            Explanation text
        """
        context = self.current_paper['summary'] if self.current_paper else None
        
        explanation = self.summarizer.explain_concept(concept, context)
        
        self.conversation_history.append({
            'type': 'explanation',
            'concept': concept,
            'content': explanation
        })
        
        return explanation
    
    def ask_about_paper(self, question: str) -> str:
        """
        Ask a question about the current paper
        
        Args:
            question: Question to ask
            
        Returns:
            Answer text
        """
        if not self.current_paper:
            return "❌ No paper selected. Select a paper first!"
        
        answer = self.summarizer.answer_question(self.current_paper, question)
        
        self.conversation_history.append({
            'type': 'question',
            'paper_id': self.current_paper['arxiv_id'],
            'question': question,
            'answer': answer
        })
        
        return answer
    
    def get_keywords(self, paper: Dict = None) -> List[str]:
        """
        Get keywords from a paper
        
        Args:
            paper: Paper dictionary (uses current if None)
            
        Returns:
            List of keywords
        """
        paper = paper or self.current_paper
        
        if not paper:
            return []
        
        keywords = self.summarizer.extract_keywords(paper)
        return keywords
    
    def get_qa(self, paper: Dict = None) -> Dict:
        """
        Get Q&A for a paper
        
        Args:
            paper: Paper dictionary (uses current if None)
            
        Returns:
            Q&A dictionary
        """
        paper = paper or self.current_paper
        
        if not paper:
            return {}
        
        qa = self.summarizer.generate_qa(paper)
        return qa
    
    def compare_papers(self, arxiv_id1: str, arxiv_id2: str) -> str:
        """
        Compare two papers
        
        Args:
            arxiv_id1: First paper ID
            arxiv_id2: Second paper ID
            
        Returns:
            Comparison text
        """
        paper1 = self.indexer.get_paper_by_id(arxiv_id1)
        paper2 = self.indexer.get_paper_by_id(arxiv_id2)
        
        if not (paper1 and paper2):
            return "❌ One or both papers not found"
        
        comparison = self.summarizer.compare_papers(paper1, paper2)
        
        self.conversation_history.append({
            'type': 'comparison',
            'paper1_id': arxiv_id1,
            'paper2_id': arxiv_id2,
            'content': comparison
        })
        
        return comparison
    
    def get_related_papers(self, arxiv_id: str = None, top_k: int = 5) -> List[Dict]:
        """
        Get papers related to current or specified paper
        
        Args:
            arxiv_id: Paper ID (uses current if None)
            top_k: Number of related papers
            
        Returns:
            List of related papers
        """
        paper_id = arxiv_id or (self.current_paper['arxiv_id'] if self.current_paper else None)
        
        if not paper_id:
            return []
        
        related = self.indexer.get_similar_papers(paper_id, top_k)
        return related
    
    def get_conversation_history(self) -> List[Dict]:
        """Get conversation history"""
        return self.conversation_history
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("✅ History cleared")
    
    def get_statistics(self) -> Dict:
        """Get chatbot statistics"""
        return {
            'papers_loaded': len(self.loaded_papers),
            'searches_performed': len(self.search_history),
            'conversations': len(self.conversation_history),
            'current_paper': self.current_paper['title'][:50] if self.current_paper else None,
            'index_stats': self.indexer.get_statistics()
        }


# Example usage
if __name__ == "__main__":
    print("🔬 arXiv Expert Chatbot Example\n")
    print("="*70)
    
    chatbot = arXivExpertChatbot()
    
    # Load papers
    print("\n📚 Loading papers...")
    papers = chatbot.load_papers(category="cs", max_results=20)
    
    if papers:
        print(f"\n✅ Loaded {len(papers)} papers")
        
        # Search
        print("\n🔍 Searching for 'machine learning'...")
        results = chatbot.search_papers("machine learning", top_k=3)
        
        if results:
            # Select first paper
            paper = results[0]
            chatbot.select_paper(paper['arxiv_id'])
            
            print(f"\n📄 Selected: {paper['title']}")
            
            # Get summary
            print("\n📝 Summary:")
            summary = chatbot.get_summary()
            print(summary[:300] + "...")
            
            # Get keywords
            print("\n🏷️ Keywords:")
            keywords = chatbot.get_keywords()
            print(", ".join(keywords))
    
    # Statistics
    print("\n📊 Statistics:")
    stats = chatbot.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "="*70)
