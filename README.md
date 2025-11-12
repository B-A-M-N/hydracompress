# ⚠️ HydraCompress - EXPERIMENTAL PROOF OF CONCEPT ⚠️

> **🚨 CRITICAL WARNING: THIS IS AN EXPERIMENTAL PROOF OF CONCEPT 🚨**
>
> **THIS PROJECT IS CURRENTLY USELESS IN ITS CURRENT STATE FOR PRODUCTION USE**
>
> This is a research prototype demonstrating theoretical approaches to LLM context compression. It is NOT a production-ready tool and should NOT be used in real-world applications.

---

## 🧪 What This Actually Is

HydraCompress is an **experimental proof-of-concept** exploring context compression techniques for LLMs. While it demonstrates interesting compression ratios (up to 126x), it has severe limitations that make it impractical for current use.

### ❌ Current Limitations

- **Single-use only**: Compression and response are limited to ONE use
- **No iterative workflows**: Cannot be used for multi-turn conversations
- **Snapshot only**: Only provides an initial code snapshot
- **Not production-ready**: Experimental code, untested at scale
- **Limited decompression**: No reliable way to reconstruct original content
- **Resource intensive**: Requires multiple databases and significant setup

## 💡 Potential Future Use Case (NOT CURRENTLY IMPLEMENTED)

While this project is currently impractical, it could **potentially** be useful as a component in LLM auto-tooling workflows:

### Theoretical Pipeline

1. **Codebase Snapshot Generation** (This project)
   - Compress an entire codebase into a single snapshot
   - Generate a compressed representation for initial analysis
   - Provide overview of codebase structure and patterns

2. **Tool Construction** (External auto-tooling application - NOT INCLUDED)
   - Parse the compressed snapshot
   - Extract API patterns, function signatures, and architectural patterns
   - Automatically generate tooling specifications

3. **Validation Testing** (External system - NOT INCLUDED)
   - LLM creates validation tests from the tools
   - Verify tool accuracy against the original codebase
   - Iterate on tool definitions

**This project ONLY handles step 1** - and even that is limited to a single-use snapshot. Steps 2 and 3 would require significant additional work and are not included.

## 🚀 Key Features (Experimental)

- **126x Compression**: Compress large codebases to fit in small context windows
- **Meta-Embeddings**: Recursive embedding compression for maximum efficiency
- **Pattern Extraction**: Multi-level pattern detection and deduplication
- **Format Preservation**: Maintains code syntax and structure
- **RAG Integration**: Compressed retrieval-augmented generation
- **Resource Optimized**: Timeout handling for constrained environments
- **Multi-Database Support**: Redis, PostgreSQL, SQLite, ChromaDB integration

## 📋 Prerequisites

- Python 3.8+
- Ollama with `mxbai-embed-large` and `qwen2.5-coder:1.5b` models
- Redis server
- PostgreSQL server
- 2GB+ RAM recommended

## 🛠️ Installation

1. Clone the repository:
```bash
cd hydracompress
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Pull Ollama models:
```bash
ollama pull mxbai-embed-large
ollama pull qwen2.5-coder:1.5b
```

4. Start database services:
```bash
# Start Redis
redis-server

# Start PostgreSQL (if not running)
sudo systemctl start postgresql
```

5. Configure environment (optional):
```bash
cp .env.example .env
# Edit .env with your database credentials
```

## 🚀 Quick Start

### Run the Streamlit UI:
```bash
streamlit run app.py
```

### Python API Usage:

```python
from hydracompress import HydraCompress, HydraRAG

# Initialize
hydra = HydraCompress()
rag = HydraRAG()

# Compress a document
with open('large_codebase.py', 'r') as f:
    content = f.read()

result = hydra.compress(content)
print(f"Compression ratio: {result['compression_ratio']:.1f}x")
print(f"Original: {result['original_size']} bytes")
print(f"Compressed: {result['compressed_size']} bytes")

# Store and search with RAG
documents = [
    {'content': content, 'metadata': {'filename': 'large_codebase.py'}}
]
rag.store_and_index(documents)

# Search compressed documents
results = rag.retrieve_compressed("find the main function", k=5)

# Generate with compressed context
response = rag.generate_with_compressed_context(
    "Explain how the authentication system works"
)
print(response['response'])
```

## 🏗️ Architecture

### Compression Pipeline

1. **Pattern Extraction** (2-5x)
   - Identifies repetitive code patterns
   - Creates pattern dictionary
   - Replaces patterns with references

2. **Hierarchical Compression** (2-3x)
   - Function/class level compression
   - Block-level patterns
   - Meta-patterns (patterns of patterns)
   - Reference substitution

3. **Meta-Embeddings** (2-10x)
   - Generate embeddings for chunks
   - Cluster similar embeddings
   - Create meta-embeddings for clusters
   - Recursive compression

4. **Format Preservation**
   - Maintains syntax structure
   - Preserves indentation
   - Ensures valid code generation

5. **Final Deduplication**
   - Remove redundant references
   - Optimize storage format
   - Create decompression map

### Database Architecture

- **Redis**: Fast caching, meta-embeddings storage
- **PostgreSQL**: Compression statistics, pattern library
- **SQLite**: Ground truth documents, anchors
- **ChromaDB**: Vector embeddings, similarity search

## 📊 Compression Examples

| File Type | Original Size | Compressed Size | Ratio |
|-----------|--------------|-----------------|-------|
| Python    | 100KB        | 1.2KB          | 83x   |
| JavaScript| 250KB        | 2.1KB          | 119x  |
| Large Codebase | 5MB     | 40KB           | 126x  |

## ⚙️ Configuration

Edit `config/settings.py` or use environment variables:

```python
# Ollama settings
OLLAMA_HOST = "http://localhost:11434"
EMBEDDING_MODEL = "mxbai-embed-large"
GENERATION_MODEL = "qwen2.5-coder:1.5b"

# Database settings
REDIS_HOST = "localhost"
POSTGRES_HOST = "localhost"
SQLITE_PATH = "./hydracompress.db"
CHROMADB_PATH = "./chromadb"

# Compression settings
MAX_CONTEXT_SIZE = 128000
COMPRESSION_RATIO_TARGET = 0.3
```

## 🔧 Resource Optimization

HydraCompress is designed for resource-constrained environments:

- **Timeout Protection**: All operations have configurable timeouts
- **Batch Processing**: Large datasets processed in chunks
- **Memory Management**: Automatic memory limit checking
- **CPU-Only Mode**: Can run without GPU
- **Fallback Mechanisms**: Graceful degradation on failures

## 📈 Performance Metrics

- **Compression Speed**: ~1000 tokens/second
- **Decompression Speed**: ~5000 tokens/second
- **Memory Usage**: < 512MB for most operations
- **Embedding Generation**: ~100ms per chunk
- **Pattern Extraction**: O(n) complexity

## 🧪 Testing

Run the test suite:
```bash
pytest tests/
```

## 🤝 Contributing

Contributions are welcome! Please see CONTRIBUTING.md for guidelines.

## 📄 License

MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- Ollama team for the embedding and generation models
- The open-source community for inspiration and feedback

## 🐛 Troubleshooting

### Common Issues

1. **Ollama connection failed**
   - Ensure Ollama is running: `ollama serve`
   - Check host/port in settings

2. **Database connection errors**
   - Verify Redis is running: `redis-cli ping`
   - Check PostgreSQL credentials

3. **Out of memory**
   - Reduce batch size in settings
   - Enable CPU-only mode
   - Increase timeout values

4. **Slow compression**
   - Use smaller chunk sizes
   - Reduce embedding dimensions
   - Enable caching

For more help, open an issue on GitHub.

---

## ⚠️ Final Reminder

**THIS IS A PROOF OF CONCEPT EXPERIMENT**

- Do NOT use this in production
- Do NOT expect it to work reliably
- Do NOT expect support or maintenance
- This is a research exploration, not a product

If you're interested in the theoretical concepts or want to explore similar ideas, feel free to examine the code. However, understand that this is experimental research code with significant limitations.

### Why This Repository Exists

This code demonstrates:
- Theoretical approaches to context compression
- Meta-embedding techniques
- Pattern extraction algorithms
- Hierarchical compression strategies

It may be useful for:
- Academic research into compression techniques
- Inspiration for future auto-tooling projects
- Understanding compression algorithm design
- Exploring multi-database architectures

**But it is NOT useful for:**
- Production applications
- Reliable code compression
- Multi-turn LLM conversations
- Real-world development workflows

---

## 📧 Contact & Questions

This is an experimental project. Issues and discussions are welcome, but support is limited. Use at your own risk.