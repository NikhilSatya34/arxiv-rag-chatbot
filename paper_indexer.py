"""
Paper Indexer
Creates embeddings and FAISS index for arXiv papers
Similar to Week 3 implementation
"""

import numpy as np
import json
from typing import List, Dict
import pickle

try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False
    print("⚠️ FAISS not installed - install with: pip install faiss-cpu")

try:
    from sentence_transformers import SentenceTransformer
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    print("⚠️ sentence-transformers not installed")


class PaperIndexer:
    """
    Creates and manages FAISS index for papers
    Uses sentence embeddings for semantic search
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize paper indexer
        
        Args:
            model_name: Sentence transformer model
        """
        self.papers = []
        self.embeddings = None
        self.index = None
        self.paper_ids = []
        
        # Initialize embedding model
        if HAS_TRANSFORMERS:
            print(f"✅ Loading embedding model: {model_name}")
            self.model = SentenceTransformer(model_name)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            print(f"   Embedding dimension: {self.embedding_dim}")
        else:
            self.model = None
            self.embedding_dim = 384
        
        # Initialize FAISS
        if HAS_FAISS:
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            print(f"✅ FAISS index initialized")
        else:
            self.index = None
    
    def add_papers(self, papers: List[Dict]):
        """
        Add papers to index
        
        Args:
            papers: List of paper dictionaries
        """
        print(f"\n📚 Indexing {len(papers)} papers...")
        
        self.papers = papers
        self.paper_ids = [p['arxiv_id'] for p in papers]
        
        # Create embeddings for abstracts
        abstracts = [p['summary'][:512] for p in papers]  # Limit to 512 chars
        
        if self.model and HAS_TRANSFORMERS:
            print("   Creating embeddings...")
            embeddings = self.model.encode(abstracts, show_progress_bar=True)
            self.embeddings = embeddings
            
            # Add to FAISS index
            if self.index and HAS_FAISS:
                embeddings_float = np.array(embeddings, dtype=np.float32)
                self.index.add(embeddings_float)
                print(f"   ✅ Added {len(papers)} papers to FAISS index")
        else:
            print("   ⚠️ Embedding model not available")
    
    def search_papers(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search papers using semantic similarity
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of most similar papers
        """
        if not self.model or not self.index:
            print("❌ Index not initialized")
            return []
        
        print(f"\n🔍 Searching for: '{query}'")
        
        # Create query embedding
        query_embedding = self.model.encode([query])
        query_embedding_float = np.array(query_embedding, dtype=np.float32)
        
        # Search in FAISS
        distances, indices = self.index.search(query_embedding_float, min(top_k, len(self.papers)))
        
        # Get papers
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.papers):
                paper = self.papers[idx].copy()
                paper['similarity_score'] = 1 / (1 + distance)  # Convert distance to similarity
                results.append(paper)
        
        print(f"   ✅ Found {len(results)} similar papers")
        return results
    
    def get_paper_by_id(self, arxiv_id: str) -> Dict:
        """
        Get paper by arXiv ID
        
        Args:
            arxiv_id: arXiv ID
            
        Returns:
            Paper dictionary or None
        """
        for paper in self.papers:
            if paper['arxiv_id'] == arxiv_id:
                return paper
        return None
    
    def save_index(self, index_path: str = "papers_index.faiss",
                   metadata_path: str = "papers_metadata.pkl"):
        """
        Save FAISS index and metadata
        
        Args:
            index_path: Path to save FAISS index
            metadata_path: Path to save metadata
        """
        try:
            if self.index and HAS_FAISS:
                faiss.write_index(self.index, index_path)
                print(f"✅ Saved FAISS index to {index_path}")
            
            metadata = {
                'papers': self.papers,
                'paper_ids': self.paper_ids,
                'embeddings_shape': self.embeddings.shape if self.embeddings is not None else None
            }
            
            with open(metadata_path, 'wb') as f:
                pickle.dump(metadata, f)
            
            print(f"✅ Saved metadata to {metadata_path}")
        
        except Exception as e:
            print(f"❌ Save error: {str(e)}")
    
    def load_index(self, index_path: str = "papers_index.faiss",
                   metadata_path: str = "papers_metadata.pkl"):
        """
        Load FAISS index and metadata
        
        Args:
            index_path: Path to FAISS index
            metadata_path: Path to metadata
        """
        try:
            if HAS_FAISS:
                self.index = faiss.read_index(index_path)
                print(f"✅ Loaded FAISS index from {index_path}")
            
            with open(metadata_path, 'rb') as f:
                metadata = pickle.load(f)
            
            self.papers = metadata['papers']
            self.paper_ids = metadata['paper_ids']
            
            print(f"✅ Loaded metadata from {metadata_path}")
            print(f"   Papers loaded: {len(self.papers)}")
        
        except Exception as e:
            print(f"❌ Load error: {str(e)}")
    
    def get_similar_papers(self, arxiv_id: str, top_k: int = 5) -> List[Dict]:
        """
        Find papers similar to a given paper
        
        Args:
            arxiv_id: arXiv ID of reference paper
            top_k: Number of similar papers to return
            
        Returns:
            List of similar papers
        """
        paper = self.get_paper_by_id(arxiv_id)
        if paper:
            return self.search_papers(paper['summary'], top_k)
        return []
    
    def get_statistics(self) -> Dict:
        """Get index statistics"""
        return {
            'total_papers': len(self.papers),
            'index_size': self.index.ntotal if self.index else 0,
            'embedding_dimension': self.embedding_dim,
            'has_embeddings': self.embeddings is not None
        }


# Example usage
if __name__ == "__main__":
    print("📚 Paper Indexer Example\n")
    print("="*70)
    
    # Create sample papers
    sample_papers = [
        {
            'arxiv_id': '2312.10997',
            'title': 'Deep Learning for Natural Language Processing',
            'summary': 'This paper presents advances in deep learning techniques for NLP tasks',
            'authors': ['Author A']
        },
        {
            'arxiv_id': '2312.10998',
            'title': 'Computer Vision with Transformers',
            'summary': 'We explore transformer architectures for computer vision applications',
            'authors': ['Author B']
        },
        {
            'arxiv_id': '2312.10999',
            'title': 'Machine Learning Systems',
            'summary': 'Designing and implementing efficient machine learning systems',
            'authors': ['Author C']
        }
    ]
    
    indexer = PaperIndexer()
    indexer.add_papers(sample_papers)
    
    # Search
    print("\n🔍 Searching for 'natural language'...")
    results = indexer.search_papers('natural language', top_k=3)
    
    for i, paper in enumerate(results, 1):
        print(f"\n{i}. {paper['title']}")
        print(f"   Similarity: {paper['similarity_score']:.2%}")
    
    # Statistics
    print("\n📊 Index Statistics:")
    stats = indexer.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "="*70)
