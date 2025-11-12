#!/usr/bin/env python3
"""
HydraRAG Production Server
High-performance retrieval API with <125ms latency
"""

import asyncio
import json
import time
from typing import Dict, List, Optional
from contextlib import asynccontextmanager
import uvloop
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv

# Use uvloop for better async performance
asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

# Load environment variables
load_dotenv()

# Import HydraRAG components
from hydra_rag import HydraRAG, HydraRAGConfig, RetrievalResult


# Request/Response models
class SearchRequest(BaseModel):
    query: str
    top_k: int = 10
    use_cache: bool = True
    rerank: bool = True


class IndexRequest(BaseModel):
    documents: List[Dict]
    batch_size: int = 100


class SearchResponse(BaseModel):
    query: str
    results: List[Dict]
    metrics: Dict
    cached: bool
    latency_ms: float


# Global HydraRAG instance
hydra_rag: Optional[HydraRAG] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage HydraRAG lifecycle"""
    global hydra_rag
    
    # Startup
    print("🚀 Starting HydraRAG Production Server...")
    
    config = HydraRAGConfig(
        postgres_host=os.getenv('POSTGRES_HOST', 'localhost'),
        postgres_db=os.getenv('POSTGRES_DB', 'hydracompress'),
        postgres_user=os.getenv('POSTGRES_USER', 'hydracompress_user'),
        postgres_password=os.getenv('POSTGRES_PASSWORD', 'postgres'),
        bm25_weight=float(os.getenv('BM25_WEIGHT', '0.3')),
        semantic_weight=float(os.getenv('SEMANTIC_WEIGHT', '0.7')),
        target_latency_ms=float(os.getenv('TARGET_LATENCY_MS', '125')),
        enable_cache=os.getenv('CACHE_ENABLED', 'true').lower() == 'true'
    )
    
    hydra_rag = HydraRAG(config)
    await hydra_rag.initialize()
    
    print("✅ HydraRAG initialized and ready")
    print(f"   • BM25 weight: {config.bm25_weight}")
    print(f"   • Semantic weight: {config.semantic_weight}")
    print(f"   • Target latency: {config.target_latency_ms}ms")
    print(f"   • Cache enabled: {config.enable_cache}")
    
    yield
    
    # Shutdown
    print("👋 Shutting down HydraRAG...")
    await hydra_rag.close()


# Create FastAPI app
app = FastAPI(
    title="HydraRAG API",
    description="Production-ready hybrid retrieval beating standard RAG",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "service": "HydraRAG",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "search": "/api/v1/search",
            "index": "/api/v1/index",
            "health": "/health",
            "metrics": "/metrics"
        },
        "performance": {
            "target_latency_ms": 125,
            "target_accuracy": "85-90%",
            "memory_usage": "<500MB"
        }
    }


@app.post("/api/v1/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Search endpoint with hybrid retrieval
    
    Features:
    - BM25 + Semantic search
    - Intelligent reranking
    - Multi-tier caching
    - <125ms latency
    """
    if not hydra_rag:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    start_time = time.time()
    
    try:
        # Perform retrieval
        results, metrics = await hydra_rag.retrieve(
            query=request.query,
            top_k=request.top_k,
            use_cache=request.use_cache
        )
        
        # Format results
        formatted_results = []
        for r in results:
            formatted_results.append({
                "block_id": r.block_id,
                "content": r.content,
                "compressed": r.compressed,
                "score": round(r.score, 4),
                "source": r.source,
                "metadata": r.metadata
            })
        
        latency_ms = (time.time() - start_time) * 1000
        
        return SearchResponse(
            query=request.query,
            results=formatted_results,
            metrics=metrics,
            cached=metrics.get('cache_hit', False),
            latency_ms=round(latency_ms, 2)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@app.post("/api/v1/index")
async def index(request: IndexRequest, background_tasks: BackgroundTasks):
    """
    Index documents with smart chunking
    
    Features:
    - Semantic boundary detection
    - Int8 quantized embeddings
    - Parallel BM25 + semantic indexing
    """
    if not hydra_rag:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    try:
        # Start indexing in background for large batches
        if len(request.documents) > 1000:
            background_tasks.add_task(
                hydra_rag.index_codebase,
                request.documents
            )
            return {
                "status": "indexing_started",
                "documents_queued": len(request.documents),
                "message": "Large batch indexing in background"
            }
        
        # Index immediately for small batches
        stats = await hydra_rag.index_codebase(request.documents)
        
        return {
            "status": "indexed",
            "stats": stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing error: {str(e)}")


@app.get("/health")
async def health():
    """Health check endpoint"""
    if not hydra_rag:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "reason": "Service not initialized"}
        )
    
    # Check components
    checks = {
        "semantic_search": hydra_rag.semantic_search is not None,
        "reranker": hydra_rag.reranker is not None,
        "cache": hydra_rag.cache is not None
    }
    
    all_healthy = all(checks.values())
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "components": checks,
        "timestamp": time.time()
    }


@app.get("/metrics")
async def metrics():
    """Performance metrics endpoint"""
    if not hydra_rag:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    stats = await hydra_rag.get_stats()
    
    # Add memory usage
    import psutil
    process = psutil.Process()
    memory_mb = process.memory_info().rss / 1024 / 1024
    
    return {
        "performance": stats,
        "resource_usage": {
            "memory_mb": round(memory_mb, 2),
            "memory_target_mb": 500,
            "cpu_percent": process.cpu_percent()
        },
        "cache_stats": hydra_rag.cache.get_stats() if hydra_rag.cache else None,
        "model_info": {
            "embedding_model": "mxbai-embed-large",
            "reranking_model": "orca-mini",
            "embedding_dim": 1024,
            "quantization": "int8"
        }
    }


@app.post("/api/v1/clear_cache")
async def clear_cache():
    """Clear all caches"""
    if not hydra_rag:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    if hydra_rag.cache:
        hydra_rag.cache.clear_all()
        return {"status": "cache_cleared", "message": "All cache tiers cleared"}
    
    return {"status": "no_cache", "message": "Cache not enabled"}


# Production optimizations
@app.middleware("http")
async def add_performance_headers(request, call_next):
    """Add performance monitoring headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
    response.headers["X-Model-Version"] = "HydraRAG-1.0"
    return response


if __name__ == "__main__":
    import uvicorn
    
    # Production settings
    uvicorn.run(
        "hydra_rag_production:app",
        host="0.0.0.0",
        port=8080,
        workers=4,  # Multiple workers for production
        loop="uvloop",  # Fast event loop
        log_level="info",
        access_log=True
    )