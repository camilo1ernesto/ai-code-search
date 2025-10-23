import os
import ast
import tree_sitter
from tree_sitter import Language, Parser
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import asyncio
from typing import List, Dict, Any
import json

class CodeIndexer:
    def __init__(self):
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.chroma_client = chromadb.Client(Settings(
            persist_directory="./data/chroma_db"
        ))
        self.collection = self.chroma_client.get_or_create_collection(
            name="code_embeddings",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize tree-sitter parsers for different languages
        self.parsers = {}
        self._setup_parsers()
    
    def _setup_parsers(self):
        """Setup tree-sitter parsers for different programming languages"""
        try:
            # Python parser
            PY_LANGUAGE = Language('tree_sitter_python', 'tree_sitter_python')
            self.parsers['python'] = Parser(PY_LANGUAGE)
            
            # JavaScript parser
            JS_LANGUAGE = Language('tree_sitter_javascript', 'tree_sitter_javascript')
            self.parsers['javascript'] = Parser(JS_LANGUAGE)
            
            # C# parser
            CS_LANGUAGE = Language('tree_sitter_csharp', 'tree_sitter_csharp')
            self.parsers['csharp'] = Parser(CS_LANGUAGE)
            
        except Exception as e:
            print(f"Warning: Could not setup all parsers: {e}")
    
    def _get_language_from_extension(self, file_path: str) -> str:
        """Determine programming language from file extension"""
        ext = os.path.splitext(file_path)[1].lower()
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'javascript',
            '.jsx': 'javascript',
            '.tsx': 'javascript',
            '.cs': 'csharp',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.go': 'go',
            '.rs': 'rust'
        }
        return language_map.get(ext, 'text')
    
    def _extract_functions_and_classes(self, code: str, language: str) -> List[Dict[str, Any]]:
        """Extract functions and classes from code using tree-sitter"""
        if language not in self.parsers:
            return []
        
        try:
            parser = self.parsers[language]
            tree = parser.parse(bytes(code, "utf8"))
            
            functions = []
            self._extract_nodes(tree.root_node, code, functions, language)
            return functions
        except Exception as e:
            print(f"Error parsing {language} code: {e}")
            return []
    
    def _extract_nodes(self, node, code: str, functions: List[Dict], language: str):
        """Recursively extract function and class definitions"""
        if language == 'python':
            if node.type == 'function_definition':
                name = self._get_node_text(node, code, 'identifier')
                if name:
                    functions.append({
                        'type': 'function',
                        'name': name,
                        'code': self._get_node_text(node, code),
                        'start_line': node.start_point[0] + 1,
                        'end_line': node.end_point[0] + 1
                    })
            elif node.type == 'class_definition':
                name = self._get_node_text(node, code, 'identifier')
                if name:
                    functions.append({
                        'type': 'class',
                        'name': name,
                        'code': self._get_node_text(node, code),
                        'start_line': node.start_point[0] + 1,
                        'end_line': node.end_point[0] + 1
                    })
        
        elif language == 'javascript':
            if node.type in ['function_declaration', 'method_definition', 'arrow_function']:
                name = self._get_node_text(node, code, 'identifier')
                if name:
                    functions.append({
                        'type': 'function',
                        'name': name,
                        'code': self._get_node_text(node, code),
                        'start_line': node.start_point[0] + 1,
                        'end_line': node.end_point[0] + 1
                    })
        
        elif language == 'csharp':
            if node.type in ['method_declaration', 'class_declaration']:
                name = self._get_node_text(node, code, 'identifier')
                if name:
                    functions.append({
                        'type': 'method' if 'method' in node.type else 'class',
                        'name': name,
                        'code': self._get_node_text(node, code),
                        'start_line': node.start_point[0] + 1,
                        'end_line': node.end_point[0] + 1
                    })
        
        # Recursively process child nodes
        for child in node.children:
            self._extract_nodes(child, code, functions, language)
    
    def _get_node_text(self, node, code: str, target_type: str = None) -> str:
        """Extract text content from a tree-sitter node"""
        if target_type:
            # Find child node of specific type
            for child in node.children:
                if child.type == target_type:
                    return code[child.start_byte:child.end_byte]
        else:
            # Return full node text
            return code[node.start_byte:node.end_byte]
    
    def _create_searchable_text(self, code: str, functions: List[Dict], file_path: str) -> str:
        """Create searchable text representation of code"""
        searchable_parts = []
        
        # Add file path context
        searchable_parts.append(f"File: {file_path}")
        
        # Add function/class definitions with context
        for func in functions:
            searchable_parts.append(f"{func['type'].title()}: {func['name']}")
            searchable_parts.append(func['code'])
        
        # Add full code for context
        searchable_parts.append(code)
        
        return "\n".join(searchable_parts)
    
    async def index_repository(self, repo_path: str):
        """Index all code files in a repository"""
        if not os.path.exists(repo_path):
            raise ValueError(f"Repository path does not exist: {repo_path}")
        
        indexed_files = 0
        
        # Walk through all files in the repository
        for root, dirs, files in os.walk(repo_path):
            # Skip common directories that don't contain source code
            dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', 'node_modules', '.venv', 'venv', 'env'}]
            
            for file in files:
                file_path = os.path.join(root, file)
                language = self._get_language_from_extension(file_path)
                
                # Only process source code files
                if language in ['python', 'javascript', 'csharp', 'java', 'cpp', 'c', 'go', 'rust']:
                    try:
                        await self._index_file(file_path, language)
                        indexed_files += 1
                        print(f"Indexed: {file_path}")
                    except Exception as e:
                        print(f"Error indexing {file_path}: {e}")
        
        print(f"Successfully indexed {indexed_files} files")
        return indexed_files
    
    async def _index_file(self, file_path: str, language: str):
        """Index a single file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                code = f.read()
        
        # Extract functions and classes
        functions = self._extract_functions_and_classes(code, language)
        
        # Create searchable text
        searchable_text = self._create_searchable_text(code, functions, file_path)
        
        # Generate embedding
        embedding = self.embedding_model.encode(searchable_text).tolist()
        
        # Store in ChromaDB
        self.collection.add(
            embeddings=[embedding],
            documents=[searchable_text],
            metadatas=[{
                'file_path': file_path,
                'language': language,
                'functions': json.dumps(functions),
                'code_length': len(code)
            }],
            ids=[f"{file_path}_{hash(code)}"]
        )
    
    def get_indexed_files_count(self) -> int:
        """Get the number of indexed files"""
        return self.collection.count()

