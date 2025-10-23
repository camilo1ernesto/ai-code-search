#!/usr/bin/env python3
"""
Test script to verify the AI Code Search POC setup
"""

import sys
import os

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing imports...")
    
    try:
        import fastapi
        print("✓ FastAPI imported successfully")
    except ImportError as e:
        print(f"✗ FastAPI import failed: {e}")
        return False
    
    try:
        import sentence_transformers
        print("✓ Sentence Transformers imported successfully")
    except ImportError as e:
        print(f"✗ Sentence Transformers import failed: {e}")
        return False
    
    try:
        import chromadb
        print("✓ ChromaDB imported successfully")
    except ImportError as e:
        print(f"✗ ChromaDB import failed: {e}")
        return False
    
    try:
        import tree_sitter
        print("✓ Tree-sitter imported successfully")
    except ImportError as e:
        print(f"✗ Tree-sitter import failed: {e}")
        return False
    
    return True

def test_services():
    """Test if services can be instantiated"""
    print("\nTesting services...")
    
    try:
        from services.code_indexer import CodeIndexer
        indexer = CodeIndexer()
        print("✓ CodeIndexer created successfully")
    except Exception as e:
        print(f"✗ CodeIndexer creation failed: {e}")
        return False
    
    try:
        from services.semantic_search import SemanticSearch
        search = SemanticSearch()
        print("✓ SemanticSearch created successfully")
    except Exception as e:
        print(f"✗ SemanticSearch creation failed: {e}")
        return False
    
    return True

def test_directories():
    """Test if required directories exist"""
    print("\nTesting directories...")
    
    required_dirs = ['services', 'templates', 'static', 'data']
    
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✓ {dir_name} directory exists")
        else:
            print(f"✗ {dir_name} directory missing")
            return False
    
    return True

def main():
    """Run all tests"""
    print("AI Code Search POC - Setup Test")
    print("=" * 40)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test services
    if not test_services():
        all_passed = False
    
    # Test directories
    if not test_directories():
        all_passed = False
    
    print("\n" + "=" * 40)
    if all_passed:
        print("✓ All tests passed! The setup is ready.")
        print("\nTo run the application:")
        print("  python main.py")
        print("\nThen open: http://localhost:8000")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("\nTo install missing dependencies:")
        print("  pip install -r requirements.txt")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

