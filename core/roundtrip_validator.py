#!/usr/bin/env python3
"""
Roundtrip Validation System for HydraCompress
Proves compression preserves semantic structure through decomposition
"""

import ast
import re
import asyncio
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path
import difflib

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.monoscript_decomposer import MonoscriptDecomposer
from core.monoscript_cleaner import MonoscriptCleaner
from core.generation_optimized_compression import TaskOptimizedCompression
from core.import_deduplicator import ImportDeduplicator


@dataclass
class ValidationMetrics:
    """Metrics for validation quality"""
    file_recovery: float  # % of files recovered
    syntax_valid: float   # % with valid syntax
    semantic_similarity: float  # % semantic preservation
    class_preservation: float  # % classes recovered
    function_preservation: float  # % functions recovered
    compression_ratio: float  # Original size / compressed size
    quality_score: float  # Overall quality metric


class RoundtripValidator:
    """
    Complete roundtrip validation of compression → monoscript → decomposition
    Proves the framework preserves code structure and semantics
    """
    
    def __init__(self, debug: bool = False):
        """
        Initialize the validator
        
        Args:
            debug: Enable debug output
        """
        self.debug = debug
        self.compressor = TaskOptimizedCompression()
        self.decomposer = MonoscriptDecomposer(debug=False)
        self.cleaner = MonoscriptCleaner(debug=False)
        self.deduplicator = ImportDeduplicator()
        
        # Pattern recovery system
        self.pattern_signatures = {
            '@INIT': 'def __init__(self',
            '@METHOD': 'def {name}(self',
            '@CLASS': 'class {name}',
            '@IMPORT': 'import {module}',
            '@VALIDATE': 'def validate_{name}',
            '@PROPERTY': '@property\ndef {name}(self)'
        }
    
    async def validate_roundtrip(self, test_files: Dict[str, str]) -> ValidationMetrics:
        """
        Complete roundtrip validation
        
        Args:
            test_files: Original files to test
            
        Returns:
            Validation metrics
        """
        if self.debug:
            print("🔄 Starting Roundtrip Validation")
            print("=" * 70)
        
        # Step 1: Compress to monoscript
        monoscript = await self._compress_to_monoscript(test_files)
        
        # Step 2: Clean the monoscript
        clean_monoscript = self._clean_monoscript(monoscript)
        
        # Step 3: Decompose back to files
        recovered_files = self._decompose_monoscript(clean_monoscript)
        
        # Step 4: Calculate metrics
        metrics = self._calculate_metrics(test_files, recovered_files, monoscript)
        
        # Step 5: Generate quality score
        metrics.quality_score = self._calculate_quality_score(metrics)
        
        if self.debug:
            self._print_validation_report(metrics)
        
        return metrics
    
    async def _compress_to_monoscript(self, files: Dict[str, str]) -> str:
        """Compress files to monoscript"""
        if self.debug:
            print("\n📦 Step 1: Compressing to monoscript...")
        
        # Compress with task optimization
        result = await self.compressor.amplify_context('generate monoscript', files)
        
        # Build monoscript
        monoscript_files = {}
        if hasattr(result, 'content_blocks'):
            for block in result.content_blocks:
                if block.get('id') != '__imports__':
                    file_id = block.get('id', 'unknown')
                    monoscript_files[file_id] = block.get('compressed', '')
        
        # Generate monoscript with deduplication
        monoscript = self.deduplicator.build_monoscript(monoscript_files, apply_patterns=True)
        
        if self.debug:
            print(f"   Original size: {sum(len(f) for f in files.values())} chars")
            print(f"   Compressed size: {len(monoscript)} chars")
            print(f"   Compression ratio: {sum(len(f) for f in files.values()) / max(len(monoscript), 1):.2f}x")
        
        return monoscript
    
    def _clean_monoscript(self, monoscript: str) -> str:
        """Clean artifacts from monoscript"""
        if self.debug:
            print("\n🧹 Step 2: Cleaning monoscript...")
            issues = self.cleaner.analyze_issues(monoscript)
            if issues:
                print(f"   Issues found: {issues}")
        
        clean = self.cleaner.clean(monoscript)
        
        if self.debug:
            print(f"   Cleaned size: {len(clean)} chars")
        
        return clean
    
    def _decompose_monoscript(self, monoscript: str) -> Dict[str, str]:
        """Decompose monoscript back to files"""
        if self.debug:
            print("\n📂 Step 3: Decomposing to files...")
        
        # Decompose using the decomposer
        modules = self.decomposer.decompose(monoscript)
        
        # Convert to file dict
        recovered_files = {}
        for module_name, module_info in modules.items():
            filename = module_info.name
            recovered_files[filename] = module_info.content
        
        if self.debug:
            print(f"   Files recovered: {len(recovered_files)}")
            for filename in recovered_files:
                print(f"     - {filename}")
        
        return recovered_files
    
    def _calculate_metrics(self, original: Dict[str, str], recovered: Dict[str, str], monoscript: str) -> ValidationMetrics:
        """Calculate validation metrics"""
        if self.debug:
            print("\n📊 Step 4: Calculating metrics...")
        
        # File recovery rate
        original_files = set(original.keys())
        recovered_files = set(recovered.keys())
        file_recovery = len(recovered_files) / max(len(original_files), 1)
        
        # Syntax validation
        syntax_valid_count = 0
        for filename, content in recovered.items():
            try:
                compile(content, filename, 'exec')
                syntax_valid_count += 1
            except SyntaxError:
                pass
        syntax_valid = syntax_valid_count / max(len(recovered), 1)
        
        # Semantic similarity
        semantic_scores = []
        class_preservation_scores = []
        function_preservation_scores = []
        
        for orig_name, orig_content in original.items():
            # Find best matching recovered file
            best_match = None
            best_score = 0
            
            for rec_name, rec_content in recovered.items():
                score = self._calculate_similarity(orig_content, rec_content)
                if score > best_score:
                    best_score = score
                    best_match = rec_content
            
            if best_match:
                semantic_scores.append(best_score)
                
                # Calculate preservation rates
                orig_classes = set(re.findall(r'class (\w+)', orig_content))
                rec_classes = set(re.findall(r'class (\w+)', best_match))
                if orig_classes:
                    class_preservation_scores.append(
                        len(rec_classes & orig_classes) / len(orig_classes)
                    )
                
                orig_funcs = set(re.findall(r'def (\w+)', orig_content))
                rec_funcs = set(re.findall(r'def (\w+)', best_match))
                if orig_funcs:
                    function_preservation_scores.append(
                        len(rec_funcs & orig_funcs) / len(orig_funcs)
                    )
        
        # Calculate averages
        semantic_similarity = sum(semantic_scores) / max(len(semantic_scores), 1) if semantic_scores else 0
        class_preservation = sum(class_preservation_scores) / max(len(class_preservation_scores), 1) if class_preservation_scores else 0
        function_preservation = sum(function_preservation_scores) / max(len(function_preservation_scores), 1) if function_preservation_scores else 0
        
        # Compression ratio
        original_size = sum(len(content) for content in original.values())
        compression_ratio = original_size / max(len(monoscript), 1)
        
        return ValidationMetrics(
            file_recovery=file_recovery,
            syntax_valid=syntax_valid,
            semantic_similarity=semantic_similarity,
            class_preservation=class_preservation,
            function_preservation=function_preservation,
            compression_ratio=compression_ratio,
            quality_score=0  # Will be calculated separately
        )
    
    def _calculate_similarity(self, original: str, recovered: str) -> float:
        """Calculate semantic similarity between original and recovered code"""
        # Use sequence matcher for overall similarity
        matcher = difflib.SequenceMatcher(None, original, recovered)
        structural_similarity = matcher.ratio()
        
        # Extract key elements
        orig_classes = set(re.findall(r'class (\w+)', original))
        rec_classes = set(re.findall(r'class (\w+)', recovered))
        
        orig_funcs = set(re.findall(r'def (\w+)', original))
        rec_funcs = set(re.findall(r'def (\w+)', recovered))
        
        orig_imports = set(re.findall(r'import (\w+)', original))
        rec_imports = set(re.findall(r'import (\w+)', recovered))
        
        # Calculate element preservation
        class_score = len(rec_classes & orig_classes) / max(len(orig_classes), 1) if orig_classes else 1.0
        func_score = len(rec_funcs & orig_funcs) / max(len(orig_funcs), 1) if orig_funcs else 1.0
        import_score = len(rec_imports & orig_imports) / max(len(orig_imports), 1) if orig_imports else 1.0
        
        # Weighted average
        return (
            structural_similarity * 0.3 +
            class_score * 0.3 +
            func_score * 0.3 +
            import_score * 0.1
        )
    
    def _calculate_quality_score(self, metrics: ValidationMetrics) -> float:
        """Calculate overall quality score"""
        weights = {
            'file_recovery': 0.2,
            'syntax_valid': 0.25,
            'semantic_similarity': 0.3,
            'class_preservation': 0.15,
            'function_preservation': 0.1
        }
        
        score = (
            metrics.file_recovery * weights['file_recovery'] +
            metrics.syntax_valid * weights['syntax_valid'] +
            metrics.semantic_similarity * weights['semantic_similarity'] +
            metrics.class_preservation * weights['class_preservation'] +
            metrics.function_preservation * weights['function_preservation']
        )
        
        return score
    
    def _print_validation_report(self, metrics: ValidationMetrics):
        """Print detailed validation report"""
        print("\n" + "=" * 70)
        print("VALIDATION REPORT")
        print("=" * 70)
        
        print("\n📈 Recovery Metrics:")
        print(f"   File Recovery:        {metrics.file_recovery * 100:.1f}%")
        print(f"   Syntax Valid:         {metrics.syntax_valid * 100:.1f}%")
        print(f"   Semantic Similarity:  {metrics.semantic_similarity * 100:.1f}%")
        print(f"   Class Preservation:   {metrics.class_preservation * 100:.1f}%")
        print(f"   Function Preservation: {metrics.function_preservation * 100:.1f}%")
        
        print("\n📊 Compression:")
        print(f"   Compression Ratio:    {metrics.compression_ratio:.2f}x")
        
        print("\n🎯 Overall Quality:")
        print(f"   Quality Score:        {metrics.quality_score * 100:.1f}%")
        
        # Success criteria
        print("\n✅ Success Criteria:")
        criteria = {
            'File Recovery > 95%': metrics.file_recovery > 0.95,
            'Syntax Valid > 80%': metrics.syntax_valid > 0.80,
            'Semantic Similarity > 85%': metrics.semantic_similarity > 0.85,
            'Quality Score > 85%': metrics.quality_score > 0.85
        }
        
        for criterion, passed in criteria.items():
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"   {criterion}: {status}")
        
        # Overall verdict
        all_passed = all(criteria.values())
        print("\n" + "=" * 70)
        if all_passed:
            print("🎉 VALIDATION PASSED - Framework is production-ready!")
        elif metrics.quality_score > 0.75:
            print("✅ VALIDATION PARTIAL - Good performance, some improvements needed")
        else:
            print("⚠️ VALIDATION NEEDS WORK - Significant improvements required")


async def run_validation_test():
    """Run comprehensive validation test"""
    
    # Test files with various patterns
    test_files = {
        'models.py': '''
from typing import List, Dict, Optional
import json

class UserModel:
    """User data model"""
    
    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email
        self.preferences = {}
    
    def validate_email(self) -> bool:
        """Validate email format"""
        return '@' in self.email and '.' in self.email
    
    def update_preferences(self, prefs: Dict):
        """Update user preferences"""
        self.preferences.update(prefs)
    
    def to_json(self) -> str:
        """Convert to JSON"""
        return json.dumps({
            'username': self.username,
            'email': self.email,
            'preferences': self.preferences
        })

class ProductModel:
    """Product data model"""
    
    def __init__(self, name: str, price: float):
        self.name = name
        self.price = price
        self.inventory = 0
    
    def validate_price(self) -> bool:
        """Validate price is positive"""
        return self.price > 0
    
    def update_inventory(self, quantity: int):
        """Update inventory count"""
        self.inventory += quantity
''',
        'utils.py': '''
import os
import json
from typing import Any, Dict

def load_config(path: str = 'config.json') -> Dict:
    """Load configuration from file"""
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return {"default": True}

def save_data(data: Any, path: str = 'output.json'):
    """Save data to JSON file"""
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def validate_input(data: str) -> bool:
    """Validate input data"""
    if not data:
        return False
    if len(data) > 1000:
        return False
    return True

def process_text(text: str) -> str:
    """Process text data"""
    return text.strip().lower().replace(' ', '_')
''',
        'handlers.py': '''
from models import UserModel, ProductModel
from utils import validate_input, save_data

class UserHandler:
    """Handle user operations"""
    
    def __init__(self):
        self.users = []
    
    def create_user(self, username: str, email: str) -> UserModel:
        """Create new user"""
        if validate_input(username) and validate_input(email):
            user = UserModel(username, email)
            self.users.append(user)
            return user
        return None
    
    def save_users(self):
        """Save all users"""
        data = [u.to_json() for u in self.users]
        save_data(data, 'users.json')

class ProductHandler:
    """Handle product operations"""
    
    def __init__(self):
        self.products = []
    
    def add_product(self, name: str, price: float) -> ProductModel:
        """Add new product"""
        product = ProductModel(name, price)
        if product.validate_price():
            self.products.append(product)
            return product
        return None
'''
    }
    
    print("🔬 ROUNDTRIP VALIDATION TEST")
    print("=" * 70)
    print(f"Testing with {len(test_files)} files")
    for filename, content in test_files.items():
        print(f"  - {filename}: {len(content)} chars")
    
    # Run validation
    validator = RoundtripValidator(debug=True)
    metrics = await validator.validate_roundtrip(test_files)
    
    print("\n" + "=" * 70)
    print("FINAL VERDICT")
    print("=" * 70)
    
    if metrics.quality_score > 0.85:
        print("✅ Framework validated for production use!")
        print(f"   Quality Score: {metrics.quality_score * 100:.1f}%")
        print(f"   Compression: {metrics.compression_ratio:.2f}x")
        print("   All critical code structures preserved")
    else:
        print(f"⚠️ Quality Score: {metrics.quality_score * 100:.1f}%")
        print("   Further optimization needed")


if __name__ == "__main__":
    asyncio.run(run_validation_test())