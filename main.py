from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from services.code_indexer import CodeIndexer
from services.semantic_search import SemanticSearch
import os

app = FastAPI(title="AI Code Search POC", description="Semantic search for code repositories")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize services
code_indexer = CodeIndexer()
semantic_search = SemanticSearch()

class SearchRequest(BaseModel):
    query: str
    limit: Optional[int] = 10

class SearchResult(BaseModel):
    file_path: str
    code_snippet: str
    similarity_score: float
    function_name: Optional[str] = None
    language: str

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/search", response_model=List[SearchResult])
async def search_code(request: SearchRequest):
    """Search for code using semantic similarity"""
    try:
        results = await semantic_search.search(request.query, limit=request.limit)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class IndexRequest(BaseModel):
    repo_path: str

@app.post("/index")
async def index_repository(request: IndexRequest):
    """Index a repository for semantic search"""
    try:
        await code_indexer.index_repository(request.repo_path)
        return {"message": f"Successfully indexed repository at {request.repo_path}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/stats")
async def get_stats():
    """Get statistics about the indexed code"""
    try:
        stats = semantic_search.get_index_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
