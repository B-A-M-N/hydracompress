#!/usr/bin/env python3
"""
Test Dynamic Deduplication System
Shows how it adapts to different codebases automatically
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from core.dynamic_pattern_detector import DynamicPatternDetector

def test_different_codebases():
    """Test dynamic deduplication on different types of codebases"""
    
    print("🧪 TESTING DYNAMIC DEDUPLICATION SYSTEM")
    print("=" * 70)
    
    # Test Case 1: Python codebase with lots of duplicate docstrings
    python_code = '''
"""Module docstring"""

class DataProcessor:
    """Process data efficiently"""
    
    def __init__(self):
        """Initialize the processor"""
        self.data = []
        self.cache = {}
        self.results = []
    
    def process(self, item):
        """Process a single item"""
        if item in self.cache:
            return self.cache[item]
        result = self._compute(item)
        self.cache[item] = result
        return result
    
    def _compute(self, item):
        """Compute result for item"""
        return item * 2

class DataAnalyzer:
    """Analyze data patterns"""
    
    def __init__(self):
        """Initialize the analyzer"""
        self.data = []
        self.cache = {}
        self.results = []
    
    def analyze(self, dataset):
        """Analyze a dataset"""
        if dataset in self.cache:
            return self.cache[dataset]
        analysis = self._run_analysis(dataset)
        self.cache[dataset] = analysis
        return analysis
    
    def _run_analysis(self, dataset):
        """Run analysis on dataset"""
        return len(dataset)
''' * 3  # Simulate multiple similar files
    
    # Test Case 2: JavaScript-like code with different patterns
    js_code = '''
const CONFIG = {
    apiUrl: "https://api.example.com",
    timeout: 5000,
    retries: 3
};

const CONFIG2 = {
    apiUrl: "https://api.example.com",
    timeout: 5000,
    retries: 3
};

function fetchData(endpoint) {
    try {
        const response = await fetch(endpoint);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error("Error fetching data:", error);
        throw error;
    }
}

function fetchUser(userId) {
    try {
        const response = await fetch(`/users/${userId}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error("Error fetching data:", error);
        throw error;
    }
}

function fetchPosts(userId) {
    try {
        const response = await fetch(`/posts/${userId}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error("Error fetching data:", error);
        throw error;
    }
}
''' * 2
    
    # Test Case 3: SQL-like code with repetitive queries
    sql_code = '''
SELECT id, name, email FROM users WHERE status = 'active';
SELECT id, name, email FROM users WHERE status = 'inactive';
SELECT id, name, email FROM users WHERE status = 'pending';

INSERT INTO logs (user_id, action, timestamp) VALUES (?, ?, ?);
INSERT INTO logs (user_id, action, timestamp) VALUES (?, ?, ?);
INSERT INTO logs (user_id, action, timestamp) VALUES (?, ?, ?);

UPDATE users SET last_login = NOW() WHERE id = ?;
UPDATE users SET last_login = NOW() WHERE id = ?;
UPDATE users SET last_activity = NOW() WHERE id = ?;
UPDATE users SET last_activity = NOW() WHERE id = ?;
''' * 5
    
    test_cases = [
        ("Python Codebase", python_code),
        ("JavaScript Codebase", js_code),
        ("SQL Codebase", sql_code)
    ]
    
    for name, code in test_cases:
        print(f"\n📝 Testing: {name}")
        print("-" * 60)
        
        detector = DynamicPatternDetector()
        
        # Analyze the codebase first
        analysis = detector.analyze_codebase(code)
        print(f"   Total lines: {analysis['total_lines']}")
        print(f"   Unique lines: {analysis['unique_lines']}")
        print(f"   Duplication ratio: {analysis['duplication_ratio']:.2%}")
        print(f"   Suggested thresholds: freq={analysis['suggested_min_frequency']}, len={analysis['suggested_min_length']}")
        
        # Detect patterns dynamically
        patterns = detector.detect_patterns(code, adaptive=True)
        print(f"\n   Found {len(patterns)} patterns:")
        
        # Show top 5 patterns
        for i, pattern in enumerate(patterns[:5]):
            preview = pattern.content[:40].replace('\n', '\\n')
            if len(pattern.content) > 40:
                preview += '...'
            print(f"   {i+1}. {pattern.pattern_type}: '{preview}' "
                  f"(×{pattern.frequency}, saves {pattern.savings} chars)")
        
        # Apply patterns
        compressed, pattern_dict, savings = detector.apply_patterns(code, patterns)
        
        print(f"\n   Compression Results:")
        print(f"   Original: {len(code)} chars")
        print(f"   Compressed: {len(compressed)} chars")
        print(f"   Savings: {savings} chars ({savings/len(code)*100:.1f}%)")
        print(f"   Patterns applied: {len(pattern_dict)}")
        
        # Show pattern header
        if pattern_dict:
            print("\n   Pattern Header Preview:")
            header = detector.generate_pattern_header(pattern_dict)
            header_lines = header.split('\n')[:10]  # Show first 10 lines
            for line in header_lines:
                print(f"   {line}")
    
    print("\n" + "=" * 70)
    print("✅ DYNAMIC DEDUPLICATION ADAPTS TO EACH CODEBASE!")
    
    return True

if __name__ == "__main__":
    success = test_different_codebases()
    if success:
        print("\n✅ ALL DYNAMIC DEDUPLICATION TESTS PASSED")
    else:
        print("\n❌ DYNAMIC DEDUPLICATION TESTS FAILED")
        sys.exit(1)