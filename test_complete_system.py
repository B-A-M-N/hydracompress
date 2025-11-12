#!/usr/bin/env python3
"""
Complete HydraCompress System Test
Demonstrates the full pipeline with all components working together
"""

import os
import sys
import json
import re
from typing import Dict, List, Tuple

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.compression_manifest import CompressionManifest, ManifestAwareCompressor
from core.monoscript_cleaner import MonoscriptCleaner
from core.monoscript_decomposer import MonoscriptDecomposer


def create_realistic_codebase() -> Dict[str, str]:
    """Create a realistic multi-file codebase for testing"""
    
    return {
        'models/user.py': '''"""User model module"""
import json
from typing import Dict, Optional
from datetime import datetime

class User:
    """User model with validation"""
    
    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email
        self.created_at = datetime.now()
        self.preferences = {}
    
    def validate_email(self) -> bool:
        """Validate email format"""
        if not self.email:
            return False
        if '@' not in self.email:
            return False
        if '.' not in self.email.split('@')[1]:
            return False
        return True
    
    def update_preferences(self, prefs: Dict):
        """Update user preferences"""
        self.preferences.update(prefs)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'preferences': self.preferences
        }
''',
        
        'models/product.py': '''"""Product model module"""
from typing import List, Optional
from decimal import Decimal

class Product:
    """Product model with inventory tracking"""
    
    def __init__(self, name: str, price: Decimal, sku: str):
        self.name = name
        self.price = price
        self.sku = sku
        self.inventory = 0
        self.tags = []
    
    def validate_price(self) -> bool:
        """Validate price is positive"""
        return self.price > 0
    
    def update_inventory(self, quantity: int):
        """Update inventory count"""
        self.inventory += quantity
        if self.inventory < 0:
            self.inventory = 0
    
    def add_tags(self, tags: List[str]):
        """Add product tags"""
        for tag in tags:
            if tag not in self.tags:
                self.tags.append(tag)
''',
        
        'services/auth.py': '''"""Authentication service"""
import hashlib
import secrets
from models.user import User
from typing import Optional

class AuthService:
    """Handle authentication operations"""
    
    def __init__(self):
        self.users = {}
        self.sessions = {}
    
    def register_user(self, username: str, email: str, password: str) -> Optional[User]:
        """Register new user"""
        if username in self.users:
            return None
        
        user = User(username, email)
        if not user.validate_email():
            return None
        
        # Hash password
        password_hash = self._hash_password(password)
        self.users[username] = {
            'user': user,
            'password_hash': password_hash
        }
        
        return user
    
    def _hash_password(self, password: str) -> str:
        """Hash password with salt"""
        salt = secrets.token_hex(16)
        combined = password + salt
        return hashlib.sha256(combined.encode()).hexdigest() + ':' + salt
    
    def validate_password(self, password: str, password_hash: str) -> bool:
        """Validate password against hash"""
        if ':' not in password_hash:
            return False
        
        hash_part, salt = password_hash.split(':')
        test_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return test_hash == hash_part
''',
        
        'utils/validators.py': '''"""Common validation utilities"""
import re
from typing import Any, Optional

def validate_email(email: str) -> bool:
    """Validate email format"""
    if not email:
        return False
    if '@' not in email:
        return False
    if '.' not in email.split('@')[1]:
        return False
    return True

def validate_username(username: str) -> bool:
    """Validate username format"""
    if not username:
        return False
    if len(username) < 3:
        return False
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False
    return True

def validate_password(password: str) -> bool:
    """Validate password strength"""
    if len(password) < 8:
        return False
    if not any(c.isupper() for c in password):
        return False
    if not any(c.isdigit() for c in password):
        return False
    return True

def validate_price(price: Any) -> bool:
    """Validate price is positive number"""
    try:
        return float(price) > 0
    except (ValueError, TypeError):
        return False
'''
    }


def run_complete_test():
    """Run complete system test"""
    
    print("🚀 COMPLETE HYDRCOMPRESS SYSTEM TEST")
    print("=" * 80)
    
    # Step 1: Create test codebase
    print("\n📁 Step 1: Creating test codebase...")
    codebase = create_realistic_codebase()
    total_original_size = sum(len(content) for content in codebase.values())
    
    print(f"   Files: {len(codebase)}")
    for filename, content in codebase.items():
        classes = len(re.findall(r'class \w+', content))
        functions = len(re.findall(r'def \w+', content))
        print(f"     - {filename}: {len(content)} chars ({classes} classes, {functions} functions)")
    print(f"   Total size: {total_original_size} chars")
    
    # Step 2: Compress with manifest
    print("\n📦 Step 2: Compressing with manifest...")
    compressor = ManifestAwareCompressor()
    monoscript_with_manifest, manifest = compressor.compress_with_manifest(codebase)
    
    print(f"   Patterns extracted: {len(manifest.pattern_dictionary)}")
    print(f"   Monoscript size: {len(monoscript_with_manifest)} chars")
    print(f"   Compression ratio: {manifest.overall_compression_ratio:.2f}x")
    
    # Show some patterns
    print("\n   Sample patterns extracted:")
    for i, (pattern_id, code) in enumerate(list(manifest.pattern_dictionary.items())[:3]):
        preview = code[:50].replace('\n', ' ')
        print(f"     {pattern_id}: {preview}...")
    
    # Step 3: Clean monoscript
    print("\n🧹 Step 3: Cleaning monoscript...")
    cleaner = MonoscriptCleaner()
    
    # Extract clean monoscript (without manifest for cleaning)
    clean_monoscript, extracted_manifest = CompressionManifest.extract_from_monoscript(monoscript_with_manifest)
    
    issues_before = cleaner.analyze_issues(clean_monoscript)
    if issues_before:
        print(f"   Issues found: {issues_before}")
    
    cleaned = cleaner.clean(clean_monoscript)
    
    issues_after = cleaner.analyze_issues(cleaned)
    if issues_after:
        print(f"   Issues after cleaning: {issues_after}")
    else:
        print("   ✅ No issues after cleaning")
    
    # Step 4: Decompose using manifest
    print("\n📂 Step 4: Decompressing with manifest...")
    recovered_files = compressor.decompress_with_manifest(monoscript_with_manifest)
    
    print(f"   Files recovered: {len(recovered_files)}")
    for filename in recovered_files:
        print(f"     - {filename}")
    
    # Step 5: Validate recovery
    print("\n✅ Step 5: Validating recovery...")
    
    perfect_recovery = 0
    partial_recovery = 0
    failed_recovery = 0
    
    for original_name, original_content in codebase.items():
        if original_name in recovered_files:
            recovered = recovered_files[original_name]
            
            # Check content similarity
            if original_content.strip() == recovered.strip():
                perfect_recovery += 1
                status = "✅ Perfect"
            else:
                # Check structural preservation
                orig_classes = set(re.findall(r'class (\w+)', original_content))
                rec_classes = set(re.findall(r'class (\w+)', recovered))
                
                orig_funcs = set(re.findall(r'def (\w+)', original_content))
                rec_funcs = set(re.findall(r'def (\w+)', recovered))
                
                if orig_classes == rec_classes and orig_funcs == rec_funcs:
                    partial_recovery += 1
                    status = "⚠️ Partial (structure preserved)"
                else:
                    failed_recovery += 1
                    status = "❌ Failed"
            
            print(f"   {original_name}: {status}")
        else:
            failed_recovery += 1
            print(f"   {original_name}: ❌ Not recovered")
    
    # Step 6: Calculate metrics
    print("\n📊 Step 6: System Metrics...")
    
    recovery_rate = perfect_recovery / len(codebase) * 100
    total_recovered_size = sum(len(content) for content in recovered_files.values())
    
    metrics = {
        'Files': f"{len(recovered_files)}/{len(codebase)}",
        'Perfect Recovery': f"{perfect_recovery}/{len(codebase)} ({recovery_rate:.1f}%)",
        'Compression Ratio': f"{manifest.overall_compression_ratio:.2f}x",
        'Original Size': f"{total_original_size} chars",
        'Compressed Size': f"{len(clean_monoscript)} chars",
        'Recovered Size': f"{total_recovered_size} chars",
        'Patterns Used': len(manifest.pattern_dictionary),
        'Average Pattern Reuse': f"{sum(p.occurrences for p in manifest.pattern_info.values()) / max(len(manifest.pattern_info), 1):.1f}x"
    }
    
    print("\n   System Performance:")
    for metric, value in metrics.items():
        print(f"     {metric}: {value}")
    
    # Step 7: Test decomposer without manifest (should fail)
    print("\n🔬 Step 7: Testing decomposer alone (without manifest)...")
    decomposer = MonoscriptDecomposer()
    modules = decomposer.decompose(cleaned)
    
    print(f"   Modules found by decomposer: {len(modules)}")
    print("   Note: Decomposer alone cannot recover original content without manifest!")
    
    # Final verdict
    print("\n" + "=" * 80)
    print("FINAL VERDICT")
    print("=" * 80)
    
    if recovery_rate >= 90:
        print("✅ EXCELLENT: Complete system working perfectly!")
        print("   - Compression with manifest preserves all information")
        print("   - Decompression recovers original files")
        print("   - System is production-ready")
    elif recovery_rate >= 75:
        print("⚠️ GOOD: System mostly working")
        print("   - Most files recovered successfully")
        print("   - Some improvements needed")
    else:
        print("❌ NEEDS WORK: System requires improvements")
        print("   - Recovery rate too low for production")
    
    print(f"\n🏆 Recovery Rate: {recovery_rate:.1f}%")
    print(f"🗜️ Compression: {manifest.overall_compression_ratio:.2f}x")
    
    # Show manifest summary
    print("\n📋 Manifest Summary:")
    print(manifest.get_compression_summary())
    
    return recovery_rate


if __name__ == "__main__":
    score = run_complete_test()
    print(f"\n🎯 Final Score: {score:.1f}%")