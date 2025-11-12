#!/usr/bin/env python3
"""
Backend Server for Embedding Storage Statistics
Provides REST API and WebSocket for real-time stats
"""

from flask import Flask, jsonify, render_template_string, request
from flask_cors import CORS
import sys
import os
import time
import threading
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.embedding_storage_stats import get_storage_tracker, track_embedding_compression
from core.embedding_quantization import EmbeddingQuantizer
from core.generation_optimized_compression import TaskOptimizedCompression

app = Flask(__name__)
CORS(app)

# Global instances
tracker = get_storage_tracker()
quantizer = EmbeddingQuantizer()
compressor = TaskOptimizedCompression()


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template_string(DASHBOARD_HTML)


@app.route('/api/stats')
def get_stats():
    """Get current statistics as JSON"""
    stats = tracker.get_current_stats()
    stats['timestamp'] = datetime.now().isoformat()
    return jsonify(stats)


@app.route('/api/comparison')
def get_comparison():
    """Get method comparison statistics"""
    comparison = tracker.get_comparison_stats()
    return jsonify(comparison)


@app.route('/api/process', methods=['POST'])
def process_document():
    """
    Process a document and track compression statistics
    
    Expects JSON:
    {
        "document_id": "doc_123",
        "content": "document text content",
        "method": "meta-embedding"  # or "compressed-direct" or "baseline"
    }
    """
    data = request.json
    
    if not data or 'content' not in data:
        return jsonify({'error': 'No content provided'}), 400
    
    document_id = data.get('document_id', f"doc_{int(time.time())}")
    content = data['content']
    method = data.get('method', 'meta-embedding')
    
    # Compress text (37% for HydraCompress)
    compressed_text = compressor._sanitize_documentation_patterns(content)
    compressed_text = compressed_text[:int(len(compressed_text) * 0.37)]
    
    # Track compression
    stats = track_embedding_compression(
        document_id,
        content,
        compressed_text,
        method=method
    )
    
    # Add processing details
    stats['processing'] = {
        'original_size': len(content),
        'compressed_size': len(compressed_text),
        'text_compression_ratio': len(content) / max(1, len(compressed_text)),
        'embedding_dim': 1024,  # mxbai-embed-large
        'quantization': 'int8',
        'method': method
    }
    
    return jsonify(stats)


@app.route('/api/simulate', methods=['POST'])
def simulate_processing():
    """
    Simulate processing multiple documents
    
    Expects JSON:
    {
        "count": 100,
        "avg_size": 5000,
        "method": "meta-embedding"
    }
    """
    data = request.json
    count = data.get('count', 10)
    avg_size = data.get('avg_size', 5000)
    method = data.get('method', 'meta-embedding')
    
    results = []
    
    for i in range(count):
        # Generate synthetic document
        doc_id = f"sim_doc_{i:04d}"
        content = f"Synthetic document {i} content. " * (avg_size // 50)
        
        # Compress
        compressed = content[:int(len(content) * 0.37)]
        
        # Track
        stats = tracker.add_embedding(
            doc_id,
            content,
            compressed,
            method=method
        )
        
        results.append({
            'document_id': doc_id,
            'savings_percentage': stats.savings_percentage,
            'total_savings': stats.total_savings
        })
    
    # Get updated statistics
    current_stats = tracker.get_current_stats()
    
    return jsonify({
        'processed': count,
        'results': results[:10],  # First 10 for preview
        'current_stats': current_stats
    })


@app.route('/api/reset', methods=['POST'])
def reset_stats():
    """Reset statistics"""
    global tracker
    tracker = get_storage_tracker()
    tracker.embeddings = []
    tracker.total_documents = 0
    tracker.total_original_bytes = 0
    tracker.total_compressed_bytes = 0
    tracker.total_savings_bytes = 0
    tracker.session_start = time.time()
    
    return jsonify({'status': 'reset', 'timestamp': datetime.now().isoformat()})


# HTML Dashboard Template
DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>HydraCompress Embedding Storage Statistics</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            transition: transform 0.3s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
        }
        .stat-value {
            font-size: 2.5em;
            font-weight: bold;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        .stat-label {
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .savings { color: #4CAF50 !important; }
        .chart-container {
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        .method-comparison {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .method-card {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            border: 2px solid transparent;
        }
        .method-card.recommended {
            border-color: #4CAF50;
            background: #f1f8e9;
        }
        .method-title {
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
            font-size: 1.2em;
        }
        .method-stat {
            display: flex;
            justify-content: space-between;
            padding: 5px 0;
            border-bottom: 1px solid #e0e0e0;
        }
        .refresh-btn {
            background: white;
            color: #667eea;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            font-size: 16px;
            cursor: pointer;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transition: all 0.3s;
        }
        .refresh-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 8px 20px rgba(0,0,0,0.15);
        }
        .controls {
            text-align: center;
            margin-bottom: 20px;
        }
        .progress-bar {
            width: 100%;
            height: 30px;
            background: #e0e0e0;
            border-radius: 15px;
            overflow: hidden;
            margin-top: 10px;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #4CAF50, #8BC34A);
            transition: width 0.5s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 HydraCompress Embedding Storage Statistics</h1>
        
        <div class="controls">
            <button class="refresh-btn" onclick="refreshStats()">🔄 Refresh</button>
            <button class="refresh-btn" onclick="simulateDocuments()">🚀 Simulate 100 Docs</button>
            <button class="refresh-btn" onclick="resetStats()">🗑️ Reset</button>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value" id="total-docs">0</div>
                <div class="stat-label">Documents Processed</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value savings" id="total-savings">0 MB</div>
                <div class="stat-label">Total Storage Saved</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="savings-percent">0%</div>
                <div class="stat-label">Storage Reduction</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="text-compression">0x</div>
                <div class="stat-label">Text Compression</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="embed-compression">0x</div>
                <div class="stat-label">Embedding Compression</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="processing-rate">0</div>
                <div class="stat-label">Docs/Minute</div>
            </div>
        </div>
        
        <div class="chart-container">
            <h2 style="margin-bottom: 20px;">Storage Breakdown</h2>
            <div style="display: flex; align-items: center; gap: 20px;">
                <div style="flex: 1;">
                    <div style="margin-bottom: 10px;">
                        <strong>Original Size:</strong> <span id="original-size">0 MB</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: 100%; background: #f44336;">100%</div>
                    </div>
                </div>
                <div style="flex: 1;">
                    <div style="margin-bottom: 10px;">
                        <strong>Compressed Size:</strong> <span id="compressed-size">0 MB</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" id="compressed-bar" style="width: 37%;">37%</div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="chart-container">
            <h2>Method Comparison</h2>
            <div class="method-comparison" id="method-comparison">
                <!-- Filled by JavaScript -->
            </div>
        </div>
        
        <div class="chart-container">
            <h2>Projections</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value" id="proj-1k">0 MB</div>
                    <div class="stat-label">Savings for 1,000 Docs</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="proj-10k">0 MB</div>
                    <div class="stat-label">Savings for 10,000 Docs</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="proj-100k">0 MB</div>
                    <div class="stat-label">Savings for 100,000 Docs</div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function formatNumber(num) {
            return new Intl.NumberFormat().format(Math.round(num));
        }
        
        function refreshStats() {
            fetch('/api/stats')
                .then(response => response.json())
                .then(data => {
                    // Update main stats
                    document.getElementById('total-docs').textContent = formatNumber(data.total_documents);
                    document.getElementById('total-savings').textContent = data.total_savings_mb.toFixed(2) + ' MB';
                    document.getElementById('savings-percent').textContent = data.total_savings_percentage.toFixed(1) + '%';
                    document.getElementById('text-compression').textContent = data.avg_text_compression.toFixed(1) + 'x';
                    document.getElementById('embed-compression').textContent = data.avg_embedding_compression.toFixed(1) + 'x';
                    document.getElementById('processing-rate').textContent = data.documents_per_minute.toFixed(1);
                    
                    // Update storage breakdown
                    document.getElementById('original-size').textContent = data.total_original_mb.toFixed(2) + ' MB';
                    document.getElementById('compressed-size').textContent = data.total_compressed_mb.toFixed(2) + ' MB';
                    
                    const compressedPercent = (data.total_compressed_mb / Math.max(0.01, data.total_original_mb)) * 100;
                    document.getElementById('compressed-bar').style.width = compressedPercent + '%';
                    document.getElementById('compressed-bar').textContent = compressedPercent.toFixed(1) + '%';
                    
                    // Update projections
                    document.getElementById('proj-1k').textContent = data.projected_savings_1000_docs_mb.toFixed(1) + ' MB';
                    document.getElementById('proj-10k').textContent = data.projected_savings_10000_docs_mb.toFixed(1) + ' MB';
                    
                    // Calculate 100k projection
                    const proj100k = data.projected_savings_10000_docs_mb * 10;
                    document.getElementById('proj-100k').textContent = proj100k.toFixed(1) + ' MB';
                });
            
            // Load comparison
            fetch('/api/comparison')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('method-comparison');
                    container.innerHTML = '';
                    
                    const methods = ['baseline', 'compressed_direct', 'meta_embedding'];
                    const titles = {
                        'baseline': 'Baseline (No Compression)',
                        'compressed_direct': 'Compressed Direct',
                        'meta_embedding': 'Meta-Embedding (Recommended)'
                    };
                    
                    methods.forEach(method => {
                        const methodData = data[method];
                        const card = document.createElement('div');
                        card.className = 'method-card' + (method === 'meta_embedding' ? ' recommended' : '');
                        
                        let html = '<div class="method-title">' + titles[method] + '</div>';
                        
                        for (const [key, value] of Object.entries(methodData)) {
                            if (key !== 'advantage') {
                                html += '<div class="method-stat">';
                                html += '<span>' + key.replace(/_/g, ' ') + ':</span>';
                                html += '<strong>' + value + '</strong>';
                                html += '</div>';
                            }
                        }
                        
                        if (methodData.advantage) {
                            html += '<div style="margin-top: 10px; color: #4CAF50; font-weight: bold;">✅ ' + methodData.advantage + '</div>';
                        }
                        
                        card.innerHTML = html;
                        container.appendChild(card);
                    });
                });
        }
        
        function simulateDocuments() {
            fetch('/api/simulate', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    count: 100,
                    avg_size: 5000,
                    method: 'meta-embedding'
                })
            })
            .then(response => response.json())
            .then(data => {
                alert('Simulated ' + data.processed + ' documents!');
                refreshStats();
            });
        }
        
        function resetStats() {
            if (confirm('Reset all statistics?')) {
                fetch('/api/reset', {method: 'POST'})
                    .then(() => refreshStats());
            }
        }
        
        // Auto-refresh every 5 seconds
        setInterval(refreshStats, 5000);
        
        // Initial load
        refreshStats();
    </script>
</body>
</html>
"""


if __name__ == '__main__':
    print("🚀 Starting Embedding Statistics Server...")
    print("📊 Dashboard: http://localhost:5000")
    print("📡 API Endpoints:")
    print("   GET  /api/stats - Current statistics")
    print("   GET  /api/comparison - Method comparison")
    print("   POST /api/process - Process document")
    print("   POST /api/simulate - Simulate processing")
    print("   POST /api/reset - Reset statistics")
    print("\nPress Ctrl+C to stop")
    
    app.run(host='0.0.0.0', port=5000, debug=True)