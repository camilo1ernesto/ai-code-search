from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
import json

class SemanticSearch:
    def __init__(self):
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.chroma_client = chromadb.Client(Settings(
            persist_directory="./data/chroma_db"
        ))
        self.collection = self.chroma_client.get_or_create_collection(
            name="code_embeddings",
            metadata={"hnsw:space": "cosine"}
        )
    
    async def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for code using semantic similarity"""
        if self.collection.count() == 0:
            return []
        
        # Generate embedding for the query
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] and results['metadatas'][0] else {}
                distance = results['distances'][0][i] if results['distances'] and results['distances'][0] else 0
                
                # Extract function name if available
                function_name = None
                if metadata.get('functions'):
                    try:
                        functions = json.loads(metadata['functions'])
                        if functions:
                            function_name = functions[0].get('name')
                    except:
                        pass
                
                formatted_results.append({
                    'file_path': metadata.get('file_path', ''),
                    'code_snippet': doc[:500] + '...' if len(doc) > 500 else doc,
                    'similarity_score': 1 - distance,  # Convert distance to similarity
                    'function_name': function_name,
                    'language': metadata.get('language', 'unknown')
                })
        
        return formatted_results
    
    async def search_by_language(self, query: str, language: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for code in a specific language"""
        if self.collection.count() == 0:
            return []
        
        # Generate embedding for the query
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Search with language filter
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where={"language": language}
        )
        
        # Format results (same as regular search)
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] and results['metadatas'][0] else {}
                distance = results['distances'][0][i] if results['distances'] and results['distances'][0] else 0
                
                function_name = None
                if metadata.get('functions'):
                    try:
                        functions = json.loads(metadata['functions'])
                        if functions:
                            function_name = functions[0].get('name')
                    except:
                        pass
                
                formatted_results.append({
                    'file_path': metadata.get('file_path', ''),
                    'code_snippet': doc[:500] + '...' if len(doc) > 500 else doc,
                    'similarity_score': 1 - distance,
                    'function_name': function_name,
                    'language': metadata.get('language', 'unknown')
                })
        
        return formatted_results
    
    def get_available_languages(self) -> List[str]:
        """Get list of available programming languages in the index"""
        if self.collection.count() == 0:
            return []
        
        # Get all metadata to extract unique languages
        all_results = self.collection.get()
        languages = set()
        
        if all_results['metadatas']:
            for metadata in all_results['metadatas']:
                if 'language' in metadata:
                    languages.add(metadata['language'])
        
        return list(languages)
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the indexed code"""
        total_count = self.collection.count()
        languages = self.get_available_languages()
        
        return {
            'total_files': total_count,
            'languages': languages,
            'language_count': len(languages)
        }

