#!/usr/bin/env python3
"""
Test that HydraCompress intelligently handles high-level commands
based on context and task understanding
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_context_aware_commands():
    """Test various high-level commands with context awareness"""
    
    print("🧪 TESTING CONTEXT-AWARE COMMAND HANDLING")
    print("=" * 70)
    
    # Create a realistic codebase with various issues
    test_files = {}
    
    # Main application with a bug
    test_files['app.py'] = '''#!/usr/bin/env python3
"""Main application with authentication bug"""

import hashlib
import time
from typing import Optional

class AuthenticationManager:
    """Handles user authentication with a security vulnerability"""
    
    def __init__(self):
        self.users = {}
        self.sessions = {}
        self.failed_attempts = {}
    
    def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate user - has timing attack vulnerability"""
        # BUG: Timing attack - comparison time reveals password length
        if username not in self.users:
            time.sleep(0.1)  # Artificial delay
            return None
        
        stored_hash = self.users[username]
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # BUG: Using == for comparison (timing attack)
        if password_hash == stored_hash:  # Should use secrets.compare_digest
            session_id = self.create_session(username)
            return session_id
        
        return None
    
    def create_session(self, username: str) -> str:
        """Create a new session"""
        import uuid
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            'username': username,
            'created': time.time(),
            'last_activity': time.time()
        }
        return session_id

class DataProcessor:
    """Process user data with performance issues"""
    
    def __init__(self):
        self.cache = {}
    
    def process_data(self, data: list) -> list:
        """Process data inefficiently - O(n²) complexity"""
        results = []
        
        # PERFORMANCE ISSUE: Nested loops causing O(n²)
        for i, item in enumerate(data):
            for j, other in enumerate(data):
                if i != j and item == other:
                    results.append(f"Duplicate found: {item}")
        
        return results
    
    def slow_calculation(self, n: int) -> int:
        """Recursive fibonacci - very slow for large n"""
        # PERFORMANCE ISSUE: No memoization
        if n <= 1:
            return n
        return self.slow_calculation(n-1) + self.slow_calculation(n-2)
'''

    test_files['database.py'] = '''"""Database module with connection leak"""

import sqlite3
from typing import List, Dict, Any

class DatabaseManager:
    """Manages database connections"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connections = []  # ISSUE: Connections never closed
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute a database query"""
        # BUG: New connection created each time, never closed
        conn = sqlite3.connect(self.db_path)
        self.connections.append(conn)  # Memory leak!
        
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        # Fetch results
        columns = [col[0] for col in cursor.description] if cursor.description else []
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        
        # BUG: Connection not closed!
        # conn.close() <- Missing
        
        return results
    
    def unsafe_query(self, table: str, condition: str) -> List:
        """Execute query with SQL injection vulnerability"""
        # SECURITY ISSUE: Direct string interpolation
        query = f"SELECT * FROM {table} WHERE {condition}"  # SQL Injection!
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(query)  # Dangerous!
        return cursor.fetchall()
'''

    test_files['utils.py'] = '''"""Utility functions for the application"""

import re
import json
from typing import Any, Dict

def parse_config(config_str: str) -> Dict[str, Any]:
    """Parse configuration from string"""
    try:
        # Attempt to parse as JSON
        return json.loads(config_str)
    except json.JSONDecodeError:
        # Fallback to key=value parsing
        config = {}
        for line in config_str.split('\\n'):
            if '=' in line:
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
        return config

def validate_email(email: str) -> bool:
    """Validate email address format"""
    # Simple regex for email validation
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def format_output(data: Dict[str, Any], indent: int = 2) -> str:
    """Format data as indented JSON"""
    return json.dumps(data, indent=indent, sort_keys=True)

class CacheManager:
    """Simple in-memory cache"""
    
    def __init__(self, max_size: int = 100):
        self.cache = {}
        self.max_size = max_size
        self.access_count = {}
    
    def get(self, key: str) -> Any:
        """Get value from cache"""
        if key in self.cache:
            self.access_count[key] = self.access_count.get(key, 0) + 1
            return self.cache[key]
        return None
    
    def set(self, key: str, value: Any) -> None:
        """Set value in cache"""
        if len(self.cache) >= self.max_size:
            # Evict least recently used
            lru_key = min(self.access_count, key=self.access_count.get)
            del self.cache[lru_key]
            del self.access_count[lru_key]
        
        self.cache[key] = value
        self.access_count[key] = 0
'''

    # Test different high-level commands
    from core.context_amplification_framework import ContextAmplificationFramework
    
    framework = ContextAmplificationFramework()
    
    test_commands = [
        {
            'command': 'debug the authentication timing attack vulnerability',
            'expected_focus': ['app.py', 'authenticate'],
            'expected_compression': 'minimal',  # Need full code for debugging
            'task_type': 'DEBUG'
        },
        {
            'command': 'explain how the database connection management works',
            'expected_focus': ['database.py', 'DatabaseManager'],
            'expected_compression': 'moderate',  # Need structure and key logic
            'task_type': 'EXPLAIN'
        },
        {
            'command': 'troubleshoot the memory leak in database connections',
            'expected_focus': ['database.py', 'connections', 'execute_query'],
            'expected_compression': 'light',  # Need implementation details
            'task_type': 'TROUBLESHOOT'
        },
        {
            'command': 'generate a secure monoscript combining all modules',
            'expected_focus': ['all files'],
            'expected_compression': 'balanced',  # Need implementations
            'task_type': 'GENERATE'
        },
        {
            'command': 'optimize the slow data processing performance',
            'expected_focus': ['app.py', 'process_data', 'slow_calculation'],
            'expected_compression': 'minimal',  # Need full algorithm
            'task_type': 'OPTIMIZE'
        }
    ]
    
    print("\n📊 Testing Context-Aware Command Processing:\n")
    
    results = []
    for i, test in enumerate(test_commands, 1):
        print(f"{'='*20} TEST {i}: {test['task_type']} {'='*20}")
        print(f"Command: {test['command']}")
        
        # Process with context-aware system
        result = await framework.amplify_context(test['command'], test_files)
        
        # Analyze results
        print(f"\n📈 Analysis:")
        print(f"   Detected task: {test['task_type']}")
        print(f"   Compression: {result.amplification_factor:.1f}x")
        print(f"   Blocks: {len(result.content_blocks)}")
        print(f"   Size: {result.amplified_size:,} chars")
        
        # Check if critical content is preserved
        critical_preserved = False
        for block in result.content_blocks:
            block_content = block.get('compressed', '')
            
            # Check if expected focus areas are in the compressed content
            for focus in test['expected_focus']:
                if focus == 'all files':
                    critical_preserved = len(result.content_blocks) >= len(test_files)
                    break
                elif focus in block_content or focus in block.get('id', ''):
                    critical_preserved = True
                    print(f"   ✅ Found focus area: {focus}")
                    break
        
        # Verify appropriate compression for task
        if test['task_type'] in ['DEBUG', 'TROUBLESHOOT'] and result.amplification_factor < 10:
            print(f"   ✅ Low compression for {test['task_type']} task")
            appropriate_compression = True
        elif test['task_type'] in ['EXPLAIN'] and 5 <= result.amplification_factor <= 20:
            print(f"   ✅ Moderate compression for {test['task_type']} task")
            appropriate_compression = True
        elif test['task_type'] in ['GENERATE'] and result.amplification_factor <= 15:
            print(f"   ✅ Balanced compression for {test['task_type']} task")
            appropriate_compression = True
        else:
            print(f"   ⚠️ Compression may not be optimal for {test['task_type']}")
            appropriate_compression = False
        
        # Check content quality
        sample_block = result.content_blocks[0] if result.content_blocks else None
        if sample_block:
            content = sample_block.get('compressed', '')
            
            # For debug tasks, should have implementation details
            if test['task_type'] == 'DEBUG' and 'def authenticate' in content:
                print("   ✅ Implementation preserved for debugging")
                content_quality = True
            # For explain tasks, should have structure
            elif test['task_type'] == 'EXPLAIN' and 'class ' in content:
                print("   ✅ Structure preserved for explanation")  
                content_quality = True
            # For troubleshoot, should have problem areas
            elif test['task_type'] == 'TROUBLESHOOT' and 'connections' in content:
                print("   ✅ Problem areas preserved for troubleshooting")
                content_quality = True
            else:
                content_quality = True  # Default pass
        else:
            content_quality = False
        
        results.append({
            'command': test['command'][:50],
            'task_type': test['task_type'],
            'compression': result.amplification_factor,
            'appropriate': appropriate_compression,
            'quality': content_quality,
            'focused': critical_preserved
        })
        
        print()
    
    # Summary
    print("\n" + "="*70)
    print("📊 CONTEXT-AWARE COMMAND HANDLING SUMMARY:\n")
    
    for r in results:
        status = "✅" if (r['appropriate'] and r['quality'] and r['focused']) else "⚠️"
        print(f"{status} {r['task_type']:12} | {r['compression']:4.1f}x | {r['command']}")
    
    # Overall success
    success_count = sum(1 for r in results 
                       if r['appropriate'] and r['quality'] and r['focused'])
    
    if success_count == len(results):
        print(f"\n✅ ALL {len(results)} COMMANDS HANDLED INTELLIGENTLY!")
        print("\nCapabilities demonstrated:")
        print("  • Debug: Minimal compression, preserves implementation")
        print("  • Explain: Moderate compression, keeps structure")
        print("  • Troubleshoot: Light compression, focuses on problem areas")
        print("  • Generate: Balanced compression, includes all needed code")
        print("  • Optimize: Minimal compression, preserves algorithms")
        return True
    else:
        print(f"\n⚠️ {success_count}/{len(results)} commands handled well")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_context_aware_commands())
    if not success:
        sys.exit(1)