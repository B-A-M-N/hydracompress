#!/usr/bin/env python3
"""
Test IR-based Compression Pipeline
Demonstrates how IR enables superior compression
"""

import re
from typing import Dict, List, Tuple
from core.intermediate_representation import IRSystem, IRNode
from core.compression_manifest import ManifestAwareCompressor, CompressionManifest


class IRCompressor:
    """Enhanced compressor using IR for pattern detection"""
    
    def __init__(self):
        self.ir_system = IRSystem()
        self.base_compressor = ManifestAwareCompressor()
        self.pattern_map = {}
    
    def compress_with_ir(self, files: Dict[str, str]) -> Tuple[str, CompressionManifest, Dict]:
        """Compress using IR normalization"""
        
        print("\n🚀 IR-BASED COMPRESSION PIPELINE")
        print("=" * 70)
        
        # Step 1: Normalize to IR
        print("\n📊 Step 1: Normalizing to IR...")
        ir_trees = self.ir_system.normalize_codebase(files)
        
        # Count structures
        total_nodes = 0
        total_patterns = len(self.ir_system.global_patterns)
        language_breakdown = {}
        structure_counts = {
            'classes': 0,
            'functions': 0,
            'methods': 0,
            'imports': 0
        }
        
        for tree in ir_trees.values():
            total_nodes += self._count_nodes(tree)
            
            # Language breakdown
            lang = tree.language
            language_breakdown[lang] = language_breakdown.get(lang, 0) + 1
            
            # Structure analysis
            for child in tree.children:
                if child.node_type.value == 'class':
                    structure_counts['classes'] += 1
                    structure_counts['methods'] += len(child.children)
                elif child.node_type.value == 'function':
                    structure_counts['functions'] += 1
                elif child.node_type.value == 'import':
                    structure_counts['imports'] += 1
        
        print(f"   Total IR nodes: {total_nodes}")
        print(f"   Global patterns found: {total_patterns}")
        print(f"   Languages: {language_breakdown}")
        print(f"   Structures: {structure_counts['classes']} classes, {structure_counts['functions']} functions, {structure_counts['methods']} methods, {structure_counts['imports']} imports")
        
        # Step 2: Create pattern dictionary
        print("\n🔍 Step 2: Building pattern dictionary...")
        pattern_dict = {}
        pattern_counter = 0
        
        # Add global patterns to dictionary
        for pattern in sorted(self.ir_system.global_patterns, 
                            key=lambda p: p.compression_ratio, 
                            reverse=True)[:100]:  # Top 100 patterns
            pattern_id = f"@IR_PAT_{pattern_counter:04d}"
            
            # Store first occurrence as template
            if pattern.occurrences:
                pattern_dict[pattern_id] = self._serialize_node(pattern.occurrences[0])
                self.pattern_map[pattern.signature] = pattern_id
                pattern_counter += 1
        
        print(f"   Pattern dictionary size: {len(pattern_dict)}")
        
        # Step 3: Generate compressed representation
        print("\n🗜️ Step 3: Generating compressed monoscript...")
        compressed_files = {}
        
        for filepath, tree in ir_trees.items():
            compressed = self._compress_tree(tree)
            compressed_files[filepath] = compressed
        
        # Step 4: Build monoscript with manifest
        print("\n📦 Step 4: Building monoscript with manifest...")
        
        # Create manifest
        manifest = CompressionManifest()
        
        # Add patterns to manifest
        for pattern_id, pattern_code in pattern_dict.items():
            manifest.add_pattern(pattern_id, pattern_code, "ir_pattern")
        
        # Build monoscript sections
        monoscript_parts = []
        
        for filepath, compressed in compressed_files.items():
            # Add file metadata to manifest
            original = files[filepath]
            patterns_used = re.findall(r'@IR_PAT_\d{4}', compressed)
            imports = re.findall(r'^(?:from|import)\s+\S+', original, re.MULTILINE)
            
            manifest.add_file_metadata(
                filename=filepath,
                original_content=original,
                compressed_content=compressed,
                patterns_used=patterns_used,
                imports=imports
            )
            
            # Track pattern usage
            for pattern_id in patterns_used:
                manifest.record_pattern_usage(pattern_id, filepath)
            
            # Add to monoscript
            monoscript_parts.append(f"# === {filepath} ===\n{compressed}")
        
        # Combine into monoscript
        monoscript = "\n\n".join(monoscript_parts)
        
        # Calculate statistics
        manifest.calculate_statistics()
        
        # Embed manifest
        monoscript_with_manifest = manifest.embed_in_monoscript(monoscript)
        
        # Collect stats
        stats = {
            'ir_nodes': total_nodes,
            'global_patterns': total_patterns,
            'pattern_dict_size': len(pattern_dict),
            'original_size': sum(len(content) for content in files.values()),
            'compressed_size': len(monoscript),
            'with_manifest_size': len(monoscript_with_manifest),
            'compression_ratio': manifest.overall_compression_ratio,
            'languages': language_breakdown,
            'structures': structure_counts,
            'pattern_reuse': sum(p.occurrences for p in manifest.pattern_info.values()) / max(len(manifest.pattern_info), 1),
            'ir_compression_gain': (total_nodes - len(pattern_dict)) / max(total_nodes, 1) * 100
        }
        
        return monoscript_with_manifest, manifest, stats
    
    def decompress_with_ir(self, monoscript: str) -> Dict[str, str]:
        """Decompress using IR and manifest"""
        
        # Extract manifest
        clean_monoscript, manifest = CompressionManifest.extract_from_monoscript(monoscript)
        
        if not manifest:
            raise ValueError("No manifest found in monoscript")
        
        # Use base decompressor with manifest
        return self.base_compressor.decompress_with_manifest(monoscript, manifest)
    
    def _count_nodes(self, node: IRNode) -> int:
        """Count total nodes in IR tree"""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    def _serialize_node(self, node: IRNode) -> str:
        """Serialize IR node to string representation"""
        # Simple serialization for demo
        lines = []
        
        if node.node_type.value == "class":
            lines.append(f"class {node.name}:")
            for child in node.children:
                if child.node_type.value == "method":
                    lines.append(f"    def {child.name}(self):")
                    lines.append("        pass")
        elif node.node_type.value == "function":
            lines.append(f"def {node.name}():")
            lines.append("    pass")
        elif node.node_type.value == "import":
            lines.append(node.metadata.get('statement', f"import {node.name}"))
        
        return '\n'.join(lines) if lines else str(node.to_dict())
    
    def _compress_tree(self, tree: IRNode) -> str:
        """Compress IR tree using pattern substitution"""
        lines = []
        
        # Process children
        for child in tree.children:
            sig = self._compute_signature(child)
            
            # Check if this matches a pattern
            if sig in self.pattern_map:
                lines.append(self.pattern_map[sig])
            else:
                # Output node directly
                serialized = self._serialize_node(child)
                lines.append(serialized)
        
        return '\n'.join(lines)
    
    def _compute_signature(self, node: IRNode) -> str:
        """Compute node signature for pattern matching"""
        sig_parts = [
            node.node_type.value,
            str(len(node.children)),
            ','.join(sorted(node.metadata.keys()))
        ]
        return '|'.join(sig_parts)


def create_complex_codebase() -> Dict[str, str]:
    """Create a complex multi-file codebase for testing"""
    
    return {
        'core/base.py': """import abc
from typing import Any, Optional

class BaseModel(abc.ABC):
    def __init__(self, name: str):
        self.name = name
        self.data = {}
    
    @abc.abstractmethod
    def validate(self) -> bool:
        pass
    
    def save(self) -> bool:
        if self.validate():
            return True
        return False

class BaseService(abc.ABC):
    def __init__(self):
        self.models = []
    
    @abc.abstractmethod
    def process(self, data: Any) -> Any:
        pass
    
    def add_model(self, model: BaseModel):
        self.models.append(model)
""",
        
        'models/user.py': """from core.base import BaseModel
from typing import Optional

class UserModel(BaseModel):
    def __init__(self, username: str, email: str):
        super().__init__(username)
        self.email = email
        self.active = True
    
    def validate(self) -> bool:
        if not self.name:
            return False
        if '@' not in self.email:
            return False
        return True
    
    def deactivate(self):
        self.active = False

class AdminModel(UserModel):
    def __init__(self, username: str, email: str):
        super().__init__(username, email)
        self.permissions = []
    
    def add_permission(self, perm: str):
        self.permissions.append(perm)
""",
        
        'models/product.py': """from core.base import BaseModel
from decimal import Decimal

class ProductModel(BaseModel):
    def __init__(self, name: str, price: Decimal):
        super().__init__(name)
        self.price = price
        self.stock = 0
    
    def validate(self) -> bool:
        if not self.name:
            return False
        if self.price <= 0:
            return False
        return True
    
    def update_stock(self, quantity: int):
        self.stock += quantity

class DigitalProduct(ProductModel):
    def __init__(self, name: str, price: Decimal):
        super().__init__(name, price)
        self.download_url = ""
    
    def set_download_url(self, url: str):
        self.download_url = url
""",
        
        'services/auth.py': """from core.base import BaseService
from models.user import UserModel
import hashlib

class AuthService(BaseService):
    def __init__(self):
        super().__init__()
        self.sessions = {}
    
    def process(self, data: dict) -> dict:
        username = data.get('username')
        password = data.get('password')
        
        if self.authenticate(username, password):
            return {'success': True, 'token': self.create_token(username)}
        return {'success': False}
    
    def authenticate(self, username: str, password: str) -> bool:
        hashed = hashlib.sha256(password.encode()).hexdigest()
        # Check against stored hash
        return True
    
    def create_token(self, username: str) -> str:
        return hashlib.md5(username.encode()).hexdigest()
""",
        
        'services/inventory.py': """from core.base import BaseService
from models.product import ProductModel

class InventoryService(BaseService):
    def __init__(self):
        super().__init__()
        self.products = {}
    
    def process(self, data: dict) -> dict:
        action = data.get('action')
        product_name = data.get('product')
        
        if action == 'check':
            return self.check_stock(product_name)
        elif action == 'update':
            quantity = data.get('quantity', 0)
            return self.update_stock(product_name, quantity)
        
        return {'error': 'Unknown action'}
    
    def check_stock(self, product_name: str) -> dict:
        if product_name in self.products:
            return {'stock': self.products[product_name].stock}
        return {'stock': 0}
    
    def update_stock(self, product_name: str, quantity: int) -> dict:
        if product_name in self.products:
            self.products[product_name].update_stock(quantity)
            return {'success': True}
        return {'success': False}
""",
        
        'utils/validators.py': """def validate_email(email: str) -> bool:
    if not email:
        return False
    if '@' not in email:
        return False
    return True

def validate_username(username: str) -> bool:
    if not username:
        return False
    if len(username) < 3:
        return False
    return True

def validate_password(password: str) -> bool:
    if len(password) < 8:
        return False
    return True

def validate_url(url: str) -> bool:
    if not url:
        return False
    if not url.startswith('http'):
        return False
    return True
"""
    }


def test_ir_compression():
    """Test the IR-based compression system"""
    
    print("🧪 TESTING IR-BASED COMPRESSION")
    print("=" * 70)
    
    # Create test codebase
    codebase = create_complex_codebase()
    
    print(f"\n📁 Test Codebase:")
    print(f"   Files: {len(codebase)}")
    total_size = sum(len(content) for content in codebase.values())
    print(f"   Total size: {total_size:,} chars")
    
    for filepath, content in codebase.items():
        classes = len(re.findall(r'class\s+\w+', content))
        functions = len(re.findall(r'def\s+\w+', content))
        print(f"     - {filepath}: {classes} classes, {functions} functions")
    
    # Initialize IR compressor
    compressor = IRCompressor()
    
    # Compress with IR
    monoscript, manifest, stats = compressor.compress_with_ir(codebase)
    
    print(f"\n📊 Compression Results:")
    print(f"   IR nodes created: {stats['ir_nodes']}")
    print(f"   Global patterns: {stats['global_patterns']}")
    print(f"   Pattern dictionary: {stats['pattern_dict_size']} patterns")
    print(f"   Original size: {stats['original_size']:,} chars")
    print(f"   Compressed size: {stats['compressed_size']:,} chars")
    print(f"   With manifest: {stats['with_manifest_size']:,} chars")
    print(f"   Compression ratio: {stats['compression_ratio']:.2f}x")
    
    print(f"\n🔬 IR Analysis:")
    print(f"   Languages: {stats['languages']}")
    print(f"   Code structures: {stats['structures']}")
    print(f"   Pattern reuse rate: {stats['pattern_reuse']:.2f}x")
    print(f"   IR compression gain: {stats['ir_compression_gain']:.1f}%")
    
    # Show pattern usage
    print(f"\n🔍 Pattern Analysis:")
    top_patterns = sorted(
        manifest.pattern_info.items(),
        key=lambda x: x[1].occurrences,
        reverse=True
    )[:5]
    
    for pattern_id, info in top_patterns:
        print(f"   {pattern_id}: {info.occurrences} uses in {len(info.files_used)} files")
    
    # Test decompression
    print(f"\n🔄 Testing Decompression...")
    recovered = compressor.decompress_with_ir(monoscript)
    
    print(f"   Files recovered: {len(recovered)}/{len(codebase)}")
    
    # Validate recovery
    print(f"\n✅ Validation:")
    perfect = 0
    structural = 0
    failed = 0
    
    for filepath, original in codebase.items():
        if filepath in recovered:
            recovered_content = recovered[filepath]
            
            # Check exact match
            if original.strip() == recovered_content.strip():
                perfect += 1
                print(f"   ✅ {filepath}: Perfect recovery")
            else:
                # Check structural preservation
                orig_classes = set(re.findall(r'class\s+(\w+)', original))
                rec_classes = set(re.findall(r'class\s+(\w+)', recovered_content))
                
                orig_funcs = set(re.findall(r'def\s+(\w+)', original))
                rec_funcs = set(re.findall(r'def\s+(\w+)', recovered_content))
                
                if orig_classes == rec_classes and orig_funcs == rec_funcs:
                    structural += 1
                    print(f"   ⚠️ {filepath}: Structure preserved")
                else:
                    failed += 1
                    print(f"   ❌ {filepath}: Recovery failed")
        else:
            failed += 1
            print(f"   ❌ {filepath}: Not recovered")
    
    # Final assessment
    recovery_rate = (perfect + structural * 0.5) / len(codebase) * 100
    
    print(f"\n🎯 Final Assessment:")
    print(f"   Perfect recovery: {perfect}/{len(codebase)}")
    print(f"   Structural preservation: {structural}/{len(codebase)}")
    print(f"   Failed: {failed}/{len(codebase)}")
    print(f"   Recovery rate: {recovery_rate:.1f}%")
    
    if stats['compression_ratio'] > 2.0 and recovery_rate > 80:
        print(f"\n✅ SUCCESS: IR-based compression achieves {stats['compression_ratio']:.2f}x compression")
        print(f"   with {recovery_rate:.1f}% recovery rate!")
    else:
        print(f"\n⚠️ NEEDS IMPROVEMENT: Compression or recovery below targets")
    
    return stats['compression_ratio'], recovery_rate


if __name__ == "__main__":
    compression_ratio, recovery_rate = test_ir_compression()
    print(f"\n📈 Metrics: {compression_ratio:.2f}x compression, {recovery_rate:.1f}% recovery")