#!/usr/bin/env python3
"""
Test all four databases in the HydraCompress hierarchical memory system
"""

import sys
import time
from datetime import datetime

print("🔮 HydraCompress Database Connection Test")
print("=" * 50)

# Test 1: Redis (L1 - Fast Cache)
print("\n📍 Testing Redis (L1 - Fast Cache)...")
try:
    import redis
    r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    
    # Test connection
    r.ping()
    
    # Test operations
    test_key = f"test_key_{int(time.time())}"
    r.set(test_key, "Hello from HydraCompress!")
    value = r.get(test_key)
    r.delete(test_key)
    
    print("✅ Redis: Connected and working!")
    print(f"   - Host: localhost:6379")
    print(f"   - Test write/read: Success")
    redis_ok = True
except Exception as e:
    print(f"❌ Redis: {e}")
    redis_ok = False

# Test 2: ChromaDB (L2 - Vector Embeddings)
print("\n📍 Testing ChromaDB (L2 - Vector Embeddings)...")
try:
    import chromadb
    from chromadb.config import Settings
    
    # Use persistent client
    client = chromadb.PersistentClient(
        path="./chromadb",
        settings=Settings(anonymized_telemetry=False)
    )
    
    # Test collection creation
    test_collection = f"test_collection_{int(time.time())}"
    collection = client.create_collection(name=test_collection)
    
    # Add test embedding
    collection.add(
        documents=["test document"],
        metadatas=[{"source": "test"}],
        ids=["test1"]
    )
    
    # Query test
    results = collection.query(
        query_texts=["test"],
        n_results=1
    )
    
    # Cleanup
    client.delete_collection(test_collection)
    
    print("✅ ChromaDB: Connected and working!")
    print(f"   - Path: ./chromadb")
    print(f"   - Test collection: Success")
    chromadb_ok = True
except Exception as e:
    print(f"❌ ChromaDB: {e}")
    chromadb_ok = False

# Test 3: SQLite (L3 - Ground Truth)
print("\n📍 Testing SQLite (L3 - Ground Truth)...")
try:
    import sqlite3
    
    # Connect to database
    conn = sqlite3.connect('./hydracompress_test.db')
    cursor = conn.cursor()
    
    # Create test table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_table (
            id INTEGER PRIMARY KEY,
            data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert test data
    cursor.execute("INSERT INTO test_table (data) VALUES (?)", ("Test from HydraCompress",))
    conn.commit()
    
    # Query test data
    cursor.execute("SELECT COUNT(*) FROM test_table")
    count = cursor.fetchone()[0]
    
    # Cleanup
    cursor.execute("DROP TABLE test_table")
    conn.commit()
    conn.close()
    
    print("✅ SQLite: Connected and working!")
    print(f"   - Path: ./hydracompress_test.db")
    print(f"   - Test table: Success")
    sqlite_ok = True
except Exception as e:
    print(f"❌ SQLite: {e}")
    sqlite_ok = False

# Test 4: PostgreSQL (L4 - Persistent Storage)
print("\n📍 Testing PostgreSQL (L4 - Persistent Storage)...")
try:
    import psycopg2
    
    # Connect to database
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="hydracompress",
        user="hydra",
        password="hydra123"
    )
    cursor = conn.cursor()
    
    # Create test table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_table (
            id SERIAL PRIMARY KEY,
            data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert test data
    cursor.execute("INSERT INTO test_table (data) VALUES (%s)", ("Test from HydraCompress",))
    conn.commit()
    
    # Query test data
    cursor.execute("SELECT COUNT(*) FROM test_table")
    count = cursor.fetchone()[0]
    
    # Cleanup
    cursor.execute("DROP TABLE test_table")
    conn.commit()
    
    cursor.close()
    conn.close()
    
    print("✅ PostgreSQL: Connected and working!")
    print(f"   - Host: localhost:5432")
    print(f"   - Database: hydracompress")
    print(f"   - Test table: Success")
    postgres_ok = True
except Exception as e:
    print(f"❌ PostgreSQL: {e}")
    postgres_ok = False

# Summary
print("\n" + "=" * 50)
print("📊 SUMMARY - Hierarchical Memory System Status:")
print("=" * 50)

statuses = [
    ("L1: Redis (Fast Cache)", redis_ok),
    ("L2: ChromaDB (Vector Embeddings)", chromadb_ok),
    ("L3: SQLite (Ground Truth)", sqlite_ok),
    ("L4: PostgreSQL (Persistent Storage)", postgres_ok)
]

all_ok = True
for name, status in statuses:
    icon = "✅" if status else "❌"
    print(f"{icon} {name}: {'ONLINE' if status else 'OFFLINE'}")
    if not status:
        all_ok = False

print("=" * 50)

if all_ok:
    print("🎉 All databases are working correctly!")
    print("   HydraCompress is ready for 126x compression!")
else:
    print("⚠️  Some databases are not available.")
    print("   Run: sudo ./install_databases.sh")
    print("   to install missing components.")

print("\nTo start HydraCompress:")
print("  python3 -m streamlit run standalone_app.py")
print("=" * 50)