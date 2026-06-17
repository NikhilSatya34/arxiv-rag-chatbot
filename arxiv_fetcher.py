"""
arXiv Paper Fetcher
Downloads and processes scientific papers from arXiv
Focuses on Computer Science papers
"""

import feedparser
import os
import json
from datetime import datetime
from typing import List, Dict
import requests


class arXivFetcher:
    """
    Fetches papers from arXiv API
    Focuses on Computer Science papers
    """
    
    def __init__(self):
        """Initialize arXiv fetcher"""
        self.base_url = "http://export.arxiv.org/api/query?"
        self.max_results = 100
        self.papers = []
        
        print("✅ arXiv Fetcher initialized")
        print("   Category: Computer Science")
        print("   Max papers: 100")
    
    def fetch_papers(self, category: str = "cs", max_results: int = 50,
                    search_query: str = None) -> List[Dict]:
        """
        Fetch papers from arXiv
        
        Args:
            category: arXiv category (cs=Computer Science)
            max_results: Number of papers to fetch
            search_query: Custom search query
            
        Returns:
            List of paper dictionaries
        """
        print(f"\n🔍 Fetching {max_results} papers from arXiv...")
        
        try:
            if search_query:
                # Custom search
                query = f"search_query={search_query}&start=0&max_results={max_results}"
            else:
                # Category search (Computer Science)
                query = f"search_query=cat:{category}&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"
            
            url = self.base_url + query
            
            print(f"   Connecting to arXiv API...")
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                print(f"⚠️ API Error: {response.status_code}")
                return []
            
            feed = feedparser.parse(response.content)
            
            papers = []
            for entry in feed.entries:
                paper = {
                    'title': entry.title,
                    'authors': [author.name for author in entry.authors],
                    'summary': entry.summary.replace('\n', ' '),
                    'arxiv_id': entry.id.split('/abs/')[-1],
                    'published': entry.published,
                    'pdf_url': f"https://arxiv.org/pdf/{entry.id.split('/abs/')[-1]}.pdf",
                    'abstract_url': entry.id,
                    'category': category
                }
                papers.append(paper)
            
            self.papers = papers
            print(f"   ✅ Downloaded {len(papers)} papers")
            
            return papers
        
        except Exception as e:
            print(f"❌ Error fetching papers: {str(e)}")
            return []
    
    def search_papers(self, query: str, max_results: int = 50) -> List[Dict]:
        """
        Search for papers by keywords
        
        Args:
            query: Search keywords
            max_results: Number of results
            
        Returns:
            List of matching papers
        """
        print(f"\n🔎 Searching for: '{query}'")
        
        try:
            full_query = f"search_query=all:{query}&start=0&max_results={max_results}"
            url = self.base_url + full_query
            
            response = requests.get(url, timeout=10)
            feed = feedparser.parse(response.content)
            
            papers = []
            for entry in feed.entries:
                paper = {
                    'title': entry.title,
                    'authors': [author.name for author in entry.authors],
                    'summary': entry.summary.replace('\n', ' '),
                    'arxiv_id': entry.id.split('/abs/')[-1],
                    'published': entry.published,
                    'pdf_url': f"https://arxiv.org/pdf/{entry.id.split('/abs/')[-1]}.pdf",
                    'abstract_url': entry.id
                }
                papers.append(paper)
            
            print(f"   ✅ Found {len(papers)} matching papers")
            return papers
        
        except Exception as e:
            print(f"❌ Search error: {str(e)}")
            return []
    
    def get_paper_details(self, arxiv_id: str) -> Dict:
        """
        Get detailed information about a specific paper
        
        Args:
            arxiv_id: arXiv ID (e.g., 2312.10997)
            
        Returns:
            Paper details dictionary
        """
        print(f"\n📄 Fetching details for paper: {arxiv_id}")
        
        try:
            query = f"id_list={arxiv_id}"
            url = self.base_url + query
            
            response = requests.get(url, timeout=10)
            feed = feedparser.parse(response.content)
            
            if feed.entries:
                entry = feed.entries[0]
                paper = {
                    'title': entry.title,
                    'authors': [author.name for author in entry.authors],
                    'summary': entry.summary,
                    'arxiv_id': arxiv_id,
                    'published': entry.published,
                    'pdf_url': f"https://arxiv.org/pdf/{arxiv_id}.pdf",
                    'abstract_url': entry.id,
                    'categories': entry.get('arxiv_primary_category', {}).get('term', 'Unknown')
                }
                
                print(f"   ✅ Retrieved: {entry.title[:50]}...")
                return paper
            
            return None
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return None
    
    def save_papers(self, filename: str = "papers.json"):
        """
        Save fetched papers to JSON file
        
        Args:
            filename: Output filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.papers, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Saved {len(self.papers)} papers to {filename}")
        
        except Exception as e:
            print(f"❌ Save error: {str(e)}")
    
    def load_papers(self, filename: str = "papers.json") -> List[Dict]:
        """
        Load papers from JSON file
        
        Args:
            filename: Input filename
            
        Returns:
            List of papers
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.papers = json.load(f)
            
            print(f"✅ Loaded {len(self.papers)} papers from {filename}")
            return self.papers
        
        except Exception as e:
            print(f"❌ Load error: {str(e)}")
            return []
    
    def get_papers_by_category(self, category: str) -> List[Dict]:
        """
        Filter papers by category
        
        Args:
            category: Category code (cs.AI, cs.CV, etc.)
            
        Returns:
            Filtered papers
        """
        filtered = [p for p in self.papers if p.get('category') == category]
        print(f"✅ Found {len(filtered)} papers in category: {category}")
        return filtered
    
    def get_papers_stats(self) -> Dict:
        """Get statistics about loaded papers"""
        return {
            'total_papers': len(self.papers),
            'authors_unique': len(set(a for p in self.papers for a in p.get('authors', []))),
            'date_range': {
                'earliest': min([p['published'] for p in self.papers]) if self.papers else None,
                'latest': max([p['published'] for p in self.papers]) if self.papers else None
            }
        }


# Example usage
if __name__ == "__main__":
    print("📚 arXiv Paper Fetcher\n")
    print("="*70)
    
    fetcher = arXivFetcher()
    
    # Fetch recent CS papers
    print("\n🔽 Fetching recent Computer Science papers...")
    papers = fetcher.fetch_papers(category="cs", max_results=10)
    
    if papers:
        print(f"\n📄 First paper:")
        print(f"   Title: {papers[0]['title']}")
        print(f"   Authors: {', '.join(papers[0]['authors'][:3])}...")
        print(f"   arXiv ID: {papers[0]['arxiv_id']}")
        print(f"   Summary: {papers[0]['summary'][:150]}...")
    
    # Search for specific topic
    print("\n\n🔎 Searching for 'machine learning'...")
    search_results = fetcher.search_papers("machine learning", max_results=5)
    
    if search_results:
        print(f"\n✅ Found {len(search_results)} papers matching 'machine learning'")
        for i, paper in enumerate(search_results[:3], 1):
            print(f"\n{i}. {paper['title'][:60]}...")
            print(f"   arXiv ID: {paper['arxiv_id']}")
    
    print("\n" + "="*70)
