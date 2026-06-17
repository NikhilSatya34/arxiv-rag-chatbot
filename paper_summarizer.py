"""
Paper Summarizer
Summarizes and explains scientific papers
Uses LLM for generation
"""

import os
from typing import Dict
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()


class PaperSummarizer:
    """
    Summarizes and explains scientific papers
    Uses Google Gemini API for generation
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize summarizer
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError("❌ GEMINI_API_KEY not found!")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("models/gemini-2.5-flash")
        
        print("✅ Paper Summarizer initialized")
    
    def summarize_paper(self, paper: Dict) -> str:
        """
        Create a summary of a paper
        
        Args:
            paper: Paper dictionary with title, summary, etc.
            
        Returns:
            Summary text
        """
        print(f"\n📝 Summarizing: {paper['title'][:60]}...")
        
        prompt = f"""Please provide a concise summary of this scientific paper:

Title: {paper['title']}
Authors: {', '.join(paper.get('authors', ['Unknown'])[:3])}
Abstract: {paper['summary']}

Provide a 3-4 sentence summary that explains:
1. What problem does the paper address?
2. What is the main contribution?
3. What are the key results?

Keep it technical but understandable."""
        
        try:
            response = self.model.generate_content(prompt)
            summary = response.text
            print(f"   ✅ Summary generated")
            return summary
        
        except Exception as e:
            return f"⚠️ Error: {str(e)}"
    
    def explain_concept(self, concept: str, paper_context: str = None) -> str:
        """
        Explain a concept from a paper
        
        Args:
            concept: Concept to explain
            paper_context: Optional paper context
            
        Returns:
            Explanation text
        """
        print(f"\n💡 Explaining concept: '{concept}'")
        
        context_part = f"\nIn the context of this paper:\n{paper_context}" if paper_context else ""
        
        prompt = f"""Explain this scientific concept in a clear, understandable way:

Concept: {concept}{context_part}

Provide:
1. Simple definition (1-2 sentences)
2. How it works (2-3 sentences)
3. Real-world application or importance
4. Related concepts to explore

Use analogies to help explain complex ideas."""
        
        try:
            response = self.model.generate_content(prompt)
            explanation = response.text
            print(f"   ✅ Explanation generated")
            return explanation
        
        except Exception as e:
            return f"⚠️ Error: {str(e)}"
    
    def generate_qa(self, paper: Dict) -> Dict[str, str]:
        """
        Generate Q&A about a paper
        
        Args:
            paper: Paper dictionary
            
        Returns:
            Dictionary with questions and answers
        """
        print(f"\n❓ Generating Q&A for: {paper['title'][:60]}...")
        
        prompt = f"""Based on this scientific paper, generate 3 important questions and answers:

Title: {paper['title']}
Summary: {paper['summary']}

Format your response as:

Q1: [Question about the paper's problem]
A1: [Answer]

Q2: [Question about the methodology]
A2: [Answer]

Q3: [Question about the implications]
A3: [Answer]"""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text
            
            # Parse Q&A
            qa_dict = {}
            lines = text.split('\n')
            current_q = None
            
            for line in lines:
                if line.startswith('Q'):
                    current_q = line
                elif line.startswith('A') and current_q:
                    qa_dict[current_q] = line
            
            print(f"   ✅ Generated {len(qa_dict)} Q&A pairs")
            return qa_dict
        
        except Exception as e:
            return {"Error": str(e)}
    
    def compare_papers(self, paper1: Dict, paper2: Dict) -> str:
        """
        Compare two papers
        
        Args:
            paper1: First paper
            paper2: Second paper
            
        Returns:
            Comparison text
        """
        print(f"\n⚖️ Comparing papers...")
        
        prompt = f"""Compare these two scientific papers:

Paper 1:
Title: {paper1['title']}
Summary: {paper1['summary'][:300]}

Paper 2:
Title: {paper2['title']}
Summary: {paper2['summary'][:300]}

Provide:
1. Similarities in approach or findings
2. Key differences
3. Which one advances the field more and why
4. How they complement each other"""
        
        try:
            response = self.model.generate_content(prompt)
            comparison = response.text
            print(f"   ✅ Comparison generated")
            return comparison
        
        except Exception as e:
            return f"⚠️ Error: {str(e)}"
    
    def extract_keywords(self, paper: Dict) -> List[str]:
        """
        Extract key concepts from a paper
        
        Args:
            paper: Paper dictionary
            
        Returns:
            List of keywords
        """
        print(f"\n🏷️ Extracting keywords...")
        
        prompt = f"""Extract 5-7 key technical terms/concepts from this paper:

Title: {paper['title']}
Summary: {paper['summary']}

Format as a comma-separated list of concepts only.
Be specific and technical."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text
            keywords = [k.strip() for k in text.split(',')]
            print(f"   ✅ Extracted {len(keywords)} keywords")
            return keywords
        
        except Exception as e:
            return []
    
    def answer_question(self, paper: Dict, question: str) -> str:
        """
        Answer a question about a specific paper
        
        Args:
            paper: Paper dictionary
            question: User's question
            
        Returns:
            Answer text
        """
        print(f"\n❓ Answering: '{question}'")
        
        prompt = f"""Based on this scientific paper, answer the user's question:

Paper:
Title: {paper['title']}
Authors: {', '.join(paper.get('authors', ['Unknown'])[:5])}
Summary: {paper['summary']}

User Question: {question}

Provide a detailed answer based on the paper's content.
If the question is not directly answered in the paper, say so."""
        
        try:
            response = self.model.generate_content(prompt)
            answer = response.text
            print(f"   ✅ Answer generated")
            return answer
        
        except Exception as e:
            return f"⚠️ Error: {str(e)}"


# Example usage
if __name__ == "__main__":
    print("📚 Paper Summarizer Example\n")
    print("="*70)
    
    sample_paper = {
        'title': 'Deep Learning for Natural Language Processing: A Survey',
        'authors': ['Author A', 'Author B'],
        'summary': 'This paper surveys recent advances in deep learning techniques for NLP tasks including transformers, language models, and attention mechanisms. We discuss state-of-the-art methods for machine translation, sentiment analysis, and question answering systems.',
        'arxiv_id': '2312.10997'
    }
    
    summarizer = PaperSummarizer()
    
    # Summarize
    print("\n📝 Summarizing paper...")
    summary = summarizer.summarize_paper(sample_paper)
    print(summary)
    
    # Explain concept
    print("\n💡 Explaining concept...")
    explanation = summarizer.explain_concept("Transformer Architecture", sample_paper['summary'])
    print(explanation[:300] + "...")
    
    # Extract keywords
    print("\n🏷️ Extracting keywords...")
    keywords = summarizer.extract_keywords(sample_paper)
    print(f"Keywords: {', '.join(keywords)}")
    
    print("\n" + "="*70)
