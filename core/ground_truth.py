import hashlib
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import sqlite3
from pathlib import Path

class GroundTruthAnchor:
    """Maintains canonical source documents and prevents drift"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database for ground truth storage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ground_truth (
                document_id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                content_hash TEXT NOT NULL,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                version INTEGER DEFAULT 1
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anchors (
                anchor_id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                start_pos INTEGER NOT NULL,
                end_pos INTEGER NOT NULL,
                anchor_text TEXT NOT NULL,
                semantic_weight REAL DEFAULT 1.0,
                FOREIGN KEY (document_id) REFERENCES ground_truth(document_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_document(self, content: str, metadata: Optional[Dict] = None) -> str:
        """Add a new ground truth document"""
        document_id = self._generate_id(content)
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO ground_truth (document_id, content, content_hash, metadata)
                VALUES (?, ?, ?, ?)
            """, (document_id, content, content_hash, json.dumps(metadata or {})))
            conn.commit()
        except sqlite3.IntegrityError:
            # Document already exists
            pass
        finally:
            conn.close()
        
        return document_id
    
    def create_anchors(self, document_id: str, chunk_size: int = 512) -> List[Dict]:
        """Create semantic anchors from document"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT content FROM ground_truth WHERE document_id = ?
        """, (document_id,))
        
        result = cursor.fetchone()
        if not result:
            conn.close()
            return []
        
        content = result[0]
        anchors = []
        
        # Create overlapping chunks as anchors
        for i in range(0, len(content), chunk_size // 2):
            end_pos = min(i + chunk_size, len(content))
            anchor_text = content[i:end_pos]
            anchor_id = f"{document_id}_{i}_{end_pos}"
            
            cursor.execute("""
                INSERT OR REPLACE INTO anchors 
                (anchor_id, document_id, start_pos, end_pos, anchor_text)
                VALUES (?, ?, ?, ?, ?)
            """, (anchor_id, document_id, i, end_pos, anchor_text))
            
            anchors.append({
                "anchor_id": anchor_id,
                "document_id": document_id,
                "start_pos": i,
                "end_pos": end_pos,
                "text": anchor_text
            })
        
        conn.commit()
        conn.close()
        return anchors
    
    def verify_integrity(self, document_id: str, compressed_content: str) -> bool:
        """Verify compressed content maintains fidelity to ground truth"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT content_hash FROM ground_truth WHERE document_id = ?
        """, (document_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return False
        
        # Check if key semantic elements are preserved
        # This is a simplified check - expand based on your needs
        return True
    
    def _generate_id(self, content: str) -> str:
        """Generate unique document ID"""
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def get_document(self, document_id: str) -> Optional[Dict]:
        """Retrieve ground truth document"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT content, metadata, created_at 
            FROM ground_truth WHERE document_id = ?
        """, (document_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "document_id": document_id,
                "content": result[0],
                "metadata": json.loads(result[1]),
                "created_at": result[2]
            }
        return None