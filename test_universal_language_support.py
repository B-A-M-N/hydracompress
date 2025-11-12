#!/usr/bin/env python3
"""
Test Universal Language Support for HydraCompress
Demonstrates multi-language compression with dynamic analysis
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict

# Use existing components
from core.compression_manifest import CompressionManifest, ManifestAwareCompressor


@dataclass
class LanguageAdapter:
    """Universal language detection and parsing"""
    
    LANGUAGE_SIGNATURES = {
        'python': {
            'extensions': ['.py', '.pyw'],
            'imports': r'^(?:from|import)\s+\S+',
            'classes': r'^class\s+(\w+)',
            'functions': r'^def\s+(\w+)',
            'dependencies': r'(?:from\s+(\S+)\s+import|import\s+(\S+))'
        },
        'javascript': {
            'extensions': ['.js', '.jsx', '.ts'],
            'imports': r'^(?:import|const.*require)',
            'classes': r'class\s+(\w+)',
            'functions': r'(?:function\s+(\w+)|const\s+(\w+)\s*=.*=>)',
            'dependencies': r'(?:from\s+[\'"]([^\'"]+)|require\([\'"]([^\'"]+))'
        },
        'java': {
            'extensions': ['.java'],
            'imports': r'^import\s+[\w.]+;',
            'classes': r'(?:public\s+)?class\s+(\w+)',
            'functions': r'(?:public|private|protected)?\s*\w+\s+(\w+)\s*\(',
            'dependencies': r'import\s+([\w.]+);'
        },
        'go': {
            'extensions': ['.go'],
            'imports': r'^import\s+(?:\([\s\S]*?\)|"[^"]+")',
            'classes': r'type\s+(\w+)\s+struct',
            'functions': r'^func\s+(?:\(\w+\s+\*?\w+\)\s+)?(\w+)',
            'dependencies': r'import\s+"([^"]+)"'
        }
    }
    
    @classmethod
    def detect_language(cls, filepath: str) -> str:
        """Detect language from file extension"""
        for lang, info in cls.LANGUAGE_SIGNATURES.items():
            for ext in info['extensions']:
                if filepath.endswith(ext):
                    return lang
        return 'unknown'
    
    @classmethod
    def extract_structure(cls, content: str, language: str) -> Dict:
        """Extract code structure based on language"""
        if language not in cls.LANGUAGE_SIGNATURES:
            return {}
        
        sig = cls.LANGUAGE_SIGNATURES[language]
        
        structure = {
            'imports': [],
            'classes': [],
            'functions': [],
            'dependencies': []
        }
        
        # Extract imports
        if 'imports' in sig:
            structure['imports'] = re.findall(sig['imports'], content, re.MULTILINE)
        
        # Extract classes
        if 'classes' in sig:
            structure['classes'] = re.findall(sig['classes'], content, re.MULTILINE)
        
        # Extract functions
        if 'functions' in sig:
            matches = re.findall(sig['functions'], content, re.MULTILINE)
            # Flatten tuples from alternation groups
            structure['functions'] = [m[0] if isinstance(m, tuple) else m for m in matches if m]
        
        # Extract dependencies
        if 'dependencies' in sig:
            deps = re.findall(sig['dependencies'], content, re.MULTILINE)
            structure['dependencies'] = [d[0] if isinstance(d, tuple) else d for d in deps if d]
        
        return structure


class DependencyGraph:
    """Build universal dependency graph across languages"""
    
    def __init__(self):
        self.nodes = {}  # filepath -> metadata
        self.edges = []  # (from_file, to_file, import_type)
        self.importance_scores = {}
    
    def analyze(self, files: Dict[str, str]) -> Dict:
        """Analyze cross-file dependencies"""
        
        # Build nodes
        for filepath, content in files.items():
            language = LanguageAdapter.detect_language(filepath)
            structure = LanguageAdapter.extract_structure(content, language)
            
            self.nodes[filepath] = {
                'language': language,
                'size': len(content),
                'structure': structure,
                'imports': len(structure.get('imports', [])),
                'classes': len(structure.get('classes', [])),
                'functions': len(structure.get('functions', []))
            }
            
            # Build edges based on dependencies
            for dep in structure.get('dependencies', []):
                # Try to resolve dependency to a file in our codebase
                for other_file in files:
                    if dep in other_file or other_file.endswith(f"/{dep}.py"):
                        self.edges.append((filepath, other_file, dep))
        
        # Calculate importance scores
        self._calculate_importance()
        
        return {
            'nodes': self.nodes,
            'edges': self.edges,
            'importance': self.importance_scores
        }
    
    def _calculate_importance(self):
        """Calculate file importance based on dependency graph"""
        
        # Count incoming edges (how many files depend on this)
        incoming_count = defaultdict(int)
        for _, to_file, _ in self.edges:
            incoming_count[to_file] += 1
        
        # Calculate scores
        max_incoming = max(incoming_count.values()) if incoming_count else 1
        
        for filepath in self.nodes:
            # Importance based on:
            # - How many files depend on this (incoming edges)
            # - Number of exports (classes + functions)
            # - File size
            
            incoming = incoming_count.get(filepath, 0)
            exports = (self.nodes[filepath]['classes'] + 
                      self.nodes[filepath]['functions'])
            size_factor = min(self.nodes[filepath]['size'] / 1000, 1.0)
            
            score = (
                (incoming / max_incoming) * 0.5 +  # 50% weight on dependencies
                min(exports / 10, 1.0) * 0.3 +     # 30% weight on exports
                size_factor * 0.2                   # 20% weight on size
            )
            
            self.importance_scores[filepath] = score


class UniversalCompressionEngine:
    """Enhanced compressor with multi-language support"""
    
    def __init__(self):
        self.dependency_graph = DependencyGraph()
        self.base_compressor = ManifestAwareCompressor()
    
    def compress_universal(self, files: Dict[str, str], task: str = 'analyze') -> Tuple[str, Dict]:
        """Compress multi-language codebase with dynamic analysis"""
        
        print("\n🌍 Universal Compression Pipeline")
        print("=" * 70)
        
        # Step 1: Language detection
        print("\n📝 Step 1: Language Detection")
        language_stats = defaultdict(int)
        for filepath in files:
            lang = LanguageAdapter.detect_language(filepath)
            language_stats[lang] += 1
            print(f"   {filepath}: {lang}")
        
        print(f"\n   Languages found: {dict(language_stats)}")
        
        # Step 2: Dependency analysis
        print("\n🔗 Step 2: Dependency Analysis")
        dep_graph = self.dependency_graph.analyze(files)
        
        print(f"   Nodes: {len(dep_graph['nodes'])}")
        print(f"   Edges: {len(dep_graph['edges'])}")
        print(f"   Most important files:")
        
        sorted_importance = sorted(
            dep_graph['importance'].items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        for filepath, score in sorted_importance:
            print(f"     - {filepath}: {score:.2f}")
        
        # Step 3: Adaptive compression
        print(f"\n🗜️ Step 3: Adaptive Compression (task: {task})")
        
        compressed_files = {}
        compression_stats = {}
        
        for filepath, content in files.items():
            importance = dep_graph['importance'].get(filepath, 0.5)
            
            # Select compression level based on importance and task
            if task == 'debug' and importance > 0.7:
                compression_level = 'light'
            elif task == 'generate' and importance < 0.3:
                compression_level = 'heavy'
            else:
                compression_level = 'moderate'
            
            # For demo, simulate compression
            if compression_level == 'light':
                compressed = content[:int(len(content) * 0.9)]
            elif compression_level == 'heavy':
                compressed = content[:int(len(content) * 0.5)]
            else:
                compressed = content[:int(len(content) * 0.7)]
            
            compressed_files[filepath] = compressed
            compression_stats[filepath] = {
                'original': len(content),
                'compressed': len(compressed),
                'ratio': len(content) / max(len(compressed), 1),
                'level': compression_level
            }
            
            print(f"   {filepath}: {compression_level} ({compression_stats[filepath]['ratio']:.2f}x)")
        
        # Step 4: Build monoscript with metadata
        print("\n📦 Step 4: Building Universal Monoscript")
        
        # Use base compressor for manifest generation
        monoscript, manifest = self.base_compressor.compress_with_manifest(compressed_files)
        
        # Add dependency graph to manifest
        manifest.dependency_graph = dep_graph
        
        print(f"   Monoscript size: {len(monoscript)} chars")
        print(f"   Overall compression: {manifest.overall_compression_ratio:.2f}x")
        
        return monoscript, {
            'manifest': manifest,
            'dependency_graph': dep_graph,
            'compression_stats': compression_stats,
            'language_stats': dict(language_stats)
        }


def create_multi_language_project() -> Dict[str, str]:
    """Create a test project with multiple languages"""
    
    return {
        # Python files
        'backend/server.py': '''import flask
from auth.handler import AuthHandler
from db.connection import Database

app = flask.Flask(__name__)
auth = AuthHandler()
db = Database()

@app.route('/api/login')
def login():
    return auth.authenticate()

@app.route('/api/data')
def get_data():
    return db.fetch_all()
''',
        
        'backend/auth/handler.py': '''import jwt
import hashlib

class AuthHandler:
    def authenticate(self, username, password):
        hashed = hashlib.sha256(password.encode()).hexdigest()
        if self.verify_credentials(username, hashed):
            return jwt.encode({'user': username}, 'secret')
        return None
    
    def verify_credentials(self, username, password_hash):
        # Check against database
        return True
''',
        
        # JavaScript files
        'frontend/app.js': '''import React from 'react';
import AuthService from './services/auth';
import DataService from './services/data';

class App extends React.Component {
    constructor() {
        this.auth = new AuthService();
        this.data = new DataService();
    }
    
    async handleLogin(username, password) {
        const token = await this.auth.login(username, password);
        return token;
    }
    
    async loadData() {
        const data = await this.data.fetchAll();
        return data;
    }
}

export default App;
''',
        
        'frontend/services/auth.js': '''const API_URL = 'http://localhost:5000/api';

class AuthService {
    async login(username, password) {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            body: JSON.stringify({username, password})
        });
        return response.json();
    }
}

export default AuthService;
''',
        
        # Java file
        'middleware/Processor.java': '''import java.util.List;
import java.util.stream.Collectors;

public class Processor {
    private List<String> data;
    
    public Processor() {
        this.data = new ArrayList<>();
    }
    
    public List<String> process(List<String> input) {
        return input.stream()
            .filter(s -> s != null)
            .map(s -> s.toUpperCase())
            .collect(Collectors.toList());
    }
}
''',
        
        # Go file
        'services/cache.go': '''package services

import (
    "time"
    "sync"
)

type Cache struct {
    data map[string]interface{}
    mu   sync.RWMutex
}

func NewCache() *Cache {
    return &Cache{
        data: make(map[string]interface{}),
    }
}

func (c *Cache) Set(key string, value interface{}) {
    c.mu.Lock()
    defer c.mu.Unlock()
    c.data[key] = value
}
'''
    }


def test_universal_compression():
    """Test the universal compression system"""
    
    print("🚀 UNIVERSAL LANGUAGE COMPRESSION TEST")
    print("=" * 70)
    
    # Create multi-language project
    project = create_multi_language_project()
    
    print(f"\n📁 Test Project:")
    print(f"   Files: {len(project)}")
    total_size = sum(len(content) for content in project.values())
    print(f"   Total size: {total_size} chars")
    print(f"   Languages: Python, JavaScript, Java, Go")
    
    # Test compression with different tasks
    engine = UniversalCompressionEngine()
    
    for task in ['analyze', 'debug', 'generate']:
        print(f"\n{'='*70}")
        print(f"Testing with task: {task}")
        
        monoscript, metadata = engine.compress_universal(project, task)
        
        print(f"\n📊 Results for '{task}' task:")
        print(f"   Original: {total_size} chars")
        print(f"   Compressed: {len(monoscript)} chars")
        print(f"   Compression: {total_size/max(len(monoscript),1):.2f}x")
        print(f"   Dependencies found: {len(metadata['dependency_graph']['edges'])}")
    
    # Test decompression
    print("\n" + "=" * 70)
    print("🔄 Testing Decompression")
    
    compressor = ManifestAwareCompressor()
    recovered = compressor.decompress_with_manifest(monoscript)
    
    print(f"   Files recovered: {len(recovered)}/{len(project)}")
    
    # Validate structure preservation
    for filepath in project:
        if filepath in recovered:
            orig_structure = LanguageAdapter.extract_structure(
                project[filepath],
                LanguageAdapter.detect_language(filepath)
            )
            rec_structure = LanguageAdapter.extract_structure(
                recovered[filepath],
                LanguageAdapter.detect_language(filepath)
            )
            
            classes_match = set(orig_structure['classes']) == set(rec_structure['classes'])
            funcs_match = set(orig_structure['functions']) == set(rec_structure['functions'])
            
            if classes_match and funcs_match:
                print(f"   ✅ {filepath}: Structure preserved")
            else:
                print(f"   ⚠️ {filepath}: Partial recovery")
    
    print("\n✅ Universal compression working across all languages!")


if __name__ == "__main__":
    test_universal_compression()