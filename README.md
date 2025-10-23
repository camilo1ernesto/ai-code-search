# AI Code Search POC

A proof-of-concept for AI-powered semantic code search that helps developers find existing implementations before writing new code. This system uses vector embeddings and semantic search to match natural language queries with code implementations across repositories.

## Features

- **Semantic Search**: Find code using natural language queries like "How do we validate user input?"
- **Multi-language Support**: Works with Python, JavaScript, C#, Java, C++, Go, and Rust
- **Function Extraction**: Automatically extracts functions and classes for better context
- **Vector Embeddings**: Uses sentence-transformers for semantic similarity
- **Web Interface**: Clean, modern web UI for searching and indexing
- **Repository Indexing**: Index entire repositories for search

## Architecture

- **FastAPI**: REST API backend
- **ChromaDB**: Vector database for embeddings storage
- **Sentence Transformers**: Text embeddings using 'all-MiniLM-L6-v2'
- **Tree-sitter**: Code parsing for multiple programming languages
- **Jinja2**: Template engine for web interface

## Installation

1. **Clone or download the project**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

4. **Open your browser** and go to `http://localhost:8000`

## Usage

### 1. Index a Repository

1. Open the web interface at `http://localhost:8000`
2. In the "Index Repository" section, enter the path to your code repository
3. Click "Index Repository" to process all source code files

### 2. Search for Code

1. In the search box, enter natural language queries like:
   - "How do we validate user input in our apps?"
   - "Find authentication functions"
   - "Show me database connection code"
   - "Where do we handle file uploads?"

2. Click "Search Code" to see semantically similar code snippets

## API Endpoints

- `GET /` - Web interface
- `POST /search` - Search for code using semantic similarity
- `POST /index` - Index a repository
- `GET /health` - Health check
- `GET /stats` - Get indexing statistics

## Example Queries

Try these example queries to test the system:

- **Authentication**: "How do we handle user login and authentication?"
- **Validation**: "Show me input validation functions"
- **Database**: "Find database query methods"
- **Error Handling**: "Where do we handle exceptions and errors?"
- **File Operations**: "Show me file reading and writing code"
- **API Calls**: "Find HTTP request functions"

## Supported Languages

- Python (.py)
- JavaScript (.js, .ts, .jsx, .tsx)
- C# (.cs)
- Java (.java)
- C++ (.cpp, .c)
- Go (.go)
- Rust (.rs)

## Configuration

The system automatically creates a `data/chroma_db` directory to store the vector embeddings. You can configure the embedding model and other settings in the service files.

## Development

### Project Structure

```
ai-code-search-poc/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── services/
│   ├── __init__.py
│   ├── code_indexer.py     # Code parsing and indexing
│   └── semantic_search.py  # Semantic search functionality
├── templates/
│   └── index.html          # Web interface
├── static/                 # Static files (CSS, JS)
├── data/                   # Vector database storage
└── tests/                  # Test files
```

### Adding New Languages

To add support for new programming languages:

1. Install the corresponding tree-sitter language package
2. Add the language mapping in `code_indexer.py`
3. Update the parser setup in `_setup_parsers()`

## Troubleshooting

- **No results found**: Make sure you've indexed at least one repository
- **Parsing errors**: Some files might have encoding issues or unsupported syntax
- **Memory issues**: Large repositories might require more RAM for processing

## Future Enhancements

- [ ] Support for more programming languages
- [ ] Code snippet highlighting
- [ ] Advanced filtering options
- [ ] Integration with Git repositories
- [ ] Code quality metrics
- [ ] Team collaboration features

## License

This is a proof-of-concept project for demonstration purposes.

