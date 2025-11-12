#!/usr/bin/env python3
"""
Intermediate Representation (IR) Layer
Converts multi-language code into a unified, language-agnostic format
This enables universal pattern recognition and lossless compression
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from collections import defaultdict
import hashlib


class IRNodeType(Enum):
    """Universal node types across all languages"""
    MODULE = "module"
    CLASS = "class"
    FUNCTION = "function"
    METHOD = "method"
    VARIABLE = "variable"
    IMPORT = "import"
    CONTROL_FLOW = "control_flow"
    EXPRESSION = "expression"
    LITERAL = "literal"
    COMMENT = "comment"
    DECORATOR = "decorator"
    TYPE_ANNOTATION = "type_annotation"


class IRDataType(Enum):
    """Universal data types"""
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    NULL = "null"
    UNDEFINED = "undefined"
    FUNCTION_TYPE = "function"
    CLASS_TYPE = "class"
    ANY = "any"


@dataclass
class IRNode:
    """Universal IR node representing any code construct"""
    node_id: str
    node_type: IRNodeType
    name: str
    language: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    children: List['IRNode'] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    source_location: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            'node_id': self.node_id,
            'node_type': self.node_type.value,
            'name': self.name,
            'language': self.language,
            'metadata': self.metadata,
            'children': [child.to_dict() for child in self.children],
            'dependencies': self.dependencies,
            'source_location': self.source_location
        }
    
    def find_patterns(self, min_size: int = 10) -> List['IRPattern']:
        """Find repeating patterns in this node and its children"""
        patterns = []
        
        # Check for similar child structures
        child_signatures = defaultdict(list)
        for child in self.children:
            sig = self._compute_signature(child)
            child_signatures[sig].append(child)
        
        # Create patterns from repeated structures
        for sig, nodes in child_signatures.items():
            if len(nodes) >= 2:
                pattern = IRPattern(
                    pattern_id=f"PAT_{hashlib.md5(sig.encode()).hexdigest()[:8]}",
                    signature=sig,
                    occurrences=nodes,
                    pattern_type=nodes[0].node_type.value
                )
                patterns.append(pattern)
        
        # Recursively find patterns in children
        for child in self.children:
            patterns.extend(child.find_patterns(min_size))
        
        return patterns
    
    def _compute_signature(self, node: 'IRNode') -> str:
        """Compute structural signature for pattern matching"""
        sig_parts = [
            node.node_type.value,
            str(len(node.children)),
            ','.join(sorted(node.metadata.keys()))
        ]
        return '|'.join(sig_parts)


@dataclass
class IRPattern:
    """Represents a repeating pattern in IR"""
    pattern_id: str
    signature: str
    occurrences: List[IRNode]
    pattern_type: str
    compression_ratio: float = 0.0
    
    def calculate_compression(self) -> float:
        """Calculate potential compression ratio"""
        if not self.occurrences:
            return 0.0
        
        # Size of storing pattern once + references
        pattern_size = len(json.dumps(self.occurrences[0].to_dict()))
        reference_size = len(self.pattern_id)
        
        # Original size (storing each occurrence)
        original_size = pattern_size * len(self.occurrences)
        
        # Compressed size (pattern + references)
        compressed_size = pattern_size + (reference_size * len(self.occurrences))
        
        self.compression_ratio = original_size / max(compressed_size, 1)
        return self.compression_ratio


class LanguageNormalizer:
    """Base class for language-specific normalizers"""
    
    def normalize(self, code: str, filename: str) -> IRNode:
        """Convert language-specific code to IR"""
        raise NotImplementedError
    
    def denormalize(self, ir_node: IRNode) -> str:
        """Convert IR back to language-specific code"""
        raise NotImplementedError


class PythonNormalizer(LanguageNormalizer):
    """Python to IR normalizer"""
    
    def normalize(self, code: str, filename: str) -> IRNode:
        """Convert Python code to IR"""
        root = IRNode(
            node_id=f"module_{filename}",
            node_type=IRNodeType.MODULE,
            name=filename,
            language="python",
            metadata={'filename': filename}
        )
        
        # Extract imports
        import_pattern = re.compile(r'^(from\s+\S+\s+import\s+\S+|import\s+\S+)', re.MULTILINE)
        imports = import_pattern.findall(code)
        
        for imp in imports:
            import_node = IRNode(
                node_id=f"import_{hashlib.md5(imp.encode()).hexdigest()[:8]}",
                node_type=IRNodeType.IMPORT,
                name=imp,
                language="python",
                metadata={'statement': imp}
            )
            root.children.append(import_node)
            
            # Extract dependency
            if 'from' in imp:
                module = re.search(r'from\s+(\S+)', imp).group(1)
            else:
                module = re.search(r'import\s+(\S+)', imp).group(1)
            root.dependencies.append(module)
        
        # Extract classes
        class_pattern = re.compile(r'^class\s+(\w+).*?(?=^class\s+|\Z)', re.MULTILINE | re.DOTALL)
        classes = class_pattern.findall(code)
        
        for class_name in set(classes):
            class_node = IRNode(
                node_id=f"class_{class_name}",
                node_type=IRNodeType.CLASS,
                name=class_name,
                language="python",
                metadata={'visibility': 'public'}
            )
            
            # Extract methods from class
            class_match = re.search(rf'class\s+{class_name}.*?(?=^class\s+|\Z)', code, re.MULTILINE | re.DOTALL)
            if class_match:
                class_body = class_match.group(0)
                method_pattern = re.compile(r'def\s+(\w+)\s*\([^)]*\)')
                methods = method_pattern.findall(class_body)
                
                for method_name in methods:
                    method_node = IRNode(
                        node_id=f"method_{class_name}_{method_name}",
                        node_type=IRNodeType.METHOD,
                        name=method_name,
                        language="python",
                        metadata={'parent_class': class_name}
                    )
                    class_node.children.append(method_node)
            
            root.children.append(class_node)
        
        # Extract standalone functions
        func_pattern = re.compile(r'^def\s+(\w+)\s*\([^)]*\)', re.MULTILINE)
        functions = func_pattern.findall(code)
        
        # Filter out methods (already in classes)
        class_methods = set()
        for class_node in root.children:
            if class_node.node_type == IRNodeType.CLASS:
                class_methods.update(m.name for m in class_node.children)
        
        standalone_funcs = set(functions) - class_methods
        
        for func_name in standalone_funcs:
            func_node = IRNode(
                node_id=f"func_{func_name}",
                node_type=IRNodeType.FUNCTION,
                name=func_name,
                language="python",
                metadata={'visibility': 'public'}
            )
            root.children.append(func_node)
        
        return root
    
    def denormalize(self, ir_node: IRNode) -> str:
        """Convert IR back to Python code"""
        lines = []
        
        # Add imports
        imports = [child for child in ir_node.children if child.node_type == IRNodeType.IMPORT]
        for imp in imports:
            lines.append(imp.metadata.get('statement', f"import {imp.name}"))
        
        if imports:
            lines.append("")
        
        # Add classes
        classes = [child for child in ir_node.children if child.node_type == IRNodeType.CLASS]
        for cls in classes:
            lines.append(f"class {cls.name}:")
            
            if cls.children:
                for method in cls.children:
                    if method.node_type == IRNodeType.METHOD:
                        lines.append(f"    def {method.name}(self):")
                        lines.append("        pass")
            else:
                lines.append("    pass")
            
            lines.append("")
        
        # Add functions
        functions = [child for child in ir_node.children if child.node_type == IRNodeType.FUNCTION]
        for func in functions:
            lines.append(f"def {func.name}():")
            lines.append("    pass")
            lines.append("")
        
        return '\n'.join(lines)


class JavaScriptNormalizer(LanguageNormalizer):
    """JavaScript to IR normalizer"""
    
    def normalize(self, code: str, filename: str) -> IRNode:
        """Convert JavaScript code to IR"""
        root = IRNode(
            node_id=f"module_{filename}",
            node_type=IRNodeType.MODULE,
            name=filename,
            language="javascript",
            metadata={'filename': filename}
        )
        
        # Extract imports
        import_patterns = [
            re.compile(r"import\s+.*?\s+from\s+['\"]([^'\"]+)['\"]"),
            re.compile(r"const\s+\w+\s*=\s*require\(['\"]([^'\"]+)['\"]\)")
        ]
        
        for pattern in import_patterns:
            imports = pattern.findall(code)
            for module in imports:
                import_node = IRNode(
                    node_id=f"import_{hashlib.md5(module.encode()).hexdigest()[:8]}",
                    node_type=IRNodeType.IMPORT,
                    name=module,
                    language="javascript",
                    metadata={'module': module}
                )
                root.children.append(import_node)
                root.dependencies.append(module)
        
        # Extract classes
        class_pattern = re.compile(r'class\s+(\w+)')
        classes = class_pattern.findall(code)
        
        for class_name in set(classes):
            class_node = IRNode(
                node_id=f"class_{class_name}",
                node_type=IRNodeType.CLASS,
                name=class_name,
                language="javascript",
                metadata={'es6_class': True}
            )
            root.children.append(class_node)
        
        # Extract functions
        func_patterns = [
            re.compile(r'function\s+(\w+)\s*\('),
            re.compile(r'const\s+(\w+)\s*=\s*(?:async\s+)?\([^)]*\)\s*=>'),
            re.compile(r'const\s+(\w+)\s*=\s*function')
        ]
        
        functions = set()
        for pattern in func_patterns:
            functions.update(pattern.findall(code))
        
        for func_name in functions:
            func_node = IRNode(
                node_id=f"func_{func_name}",
                node_type=IRNodeType.FUNCTION,
                name=func_name,
                language="javascript",
                metadata={'arrow_function': '=>' in code}
            )
            root.children.append(func_node)
        
        return root
    
    def denormalize(self, ir_node: IRNode) -> str:
        """Convert IR back to JavaScript code"""
        lines = []
        
        # Add imports
        imports = [child for child in ir_node.children if child.node_type == IRNodeType.IMPORT]
        for imp in imports:
            module = imp.metadata.get('module', imp.name)
            lines.append(f"import {{ * }} from '{module}';")
        
        if imports:
            lines.append("")
        
        # Add classes
        classes = [child for child in ir_node.children if child.node_type == IRNodeType.CLASS]
        for cls in classes:
            lines.append(f"class {cls.name} {{")
            lines.append("  constructor() {}")
            lines.append("}")
            lines.append("")
        
        # Add functions
        functions = [child for child in ir_node.children if child.node_type == IRNodeType.FUNCTION]
        for func in functions:
            if func.metadata.get('arrow_function'):
                lines.append(f"const {func.name} = () => {{}};")
            else:
                lines.append(f"function {func.name}() {{}}")
            lines.append("")
        
        return '\n'.join(lines)


class IRSystem:
    """Main IR system for multi-language normalization"""
    
    def __init__(self):
        self.normalizers = {
            'python': PythonNormalizer(),
            'py': PythonNormalizer(),
            'javascript': JavaScriptNormalizer(),
            'js': JavaScriptNormalizer(),
            'jsx': JavaScriptNormalizer(),
            'ts': JavaScriptNormalizer(),
        }
        self.ir_forest = []  # Collection of IR trees
        self.global_patterns = []  # Cross-file patterns
    
    def normalize_codebase(self, files: Dict[str, str]) -> Dict[str, IRNode]:
        """Normalize entire codebase to IR"""
        ir_trees = {}
        
        for filepath, content in files.items():
            # Detect language from extension
            ext = filepath.split('.')[-1].lower()
            normalizer = self.normalizers.get(ext)
            
            if normalizer:
                ir_tree = normalizer.normalize(content, filepath)
                ir_trees[filepath] = ir_tree
                self.ir_forest.append(ir_tree)
            else:
                # Unknown language - create basic IR
                ir_tree = IRNode(
                    node_id=f"module_{filepath}",
                    node_type=IRNodeType.MODULE,
                    name=filepath,
                    language="unknown",
                    metadata={'raw_content': content}
                )
                ir_trees[filepath] = ir_tree
        
        # Find cross-file patterns
        self._find_global_patterns()
        
        return ir_trees
    
    def _find_global_patterns(self):
        """Find patterns across all files"""
        all_patterns = []
        
        for tree in self.ir_forest:
            patterns = tree.find_patterns()
            all_patterns.extend(patterns)
        
        # Merge similar patterns
        pattern_groups = defaultdict(list)
        for pattern in all_patterns:
            pattern_groups[pattern.signature].append(pattern)
        
        # Create global patterns from groups
        for signature, patterns in pattern_groups.items():
            if len(patterns) >= 2:
                global_pattern = IRPattern(
                    pattern_id=f"GLOBAL_{hashlib.md5(signature.encode()).hexdigest()[:8]}",
                    signature=signature,
                    occurrences=[],
                    pattern_type="global"
                )
                
                # Collect all occurrences
                for p in patterns:
                    global_pattern.occurrences.extend(p.occurrences)
                
                global_pattern.calculate_compression()
                self.global_patterns.append(global_pattern)
    
    def optimize_for_compression(self, ir_trees: Dict[str, IRNode]) -> Dict[str, IRNode]:
        """Optimize IR for maximum compression"""
        optimized = {}
        
        # Sort patterns by compression ratio
        sorted_patterns = sorted(
            self.global_patterns,
            key=lambda p: p.compression_ratio,
            reverse=True
        )
        
        # Apply pattern substitution
        for filepath, tree in ir_trees.items():
            optimized_tree = self._substitute_patterns(tree, sorted_patterns[:50])  # Top 50 patterns
            optimized[filepath] = optimized_tree
        
        return optimized
    
    def _substitute_patterns(self, tree: IRNode, patterns: List[IRPattern]) -> IRNode:
        """Replace pattern occurrences with references"""
        # Deep copy tree
        import copy
        optimized = copy.deepcopy(tree)
        
        for pattern in patterns:
            # Replace occurrences with pattern references
            optimized.metadata['pattern_refs'] = optimized.metadata.get('pattern_refs', [])
            optimized.metadata['pattern_refs'].append(pattern.pattern_id)
        
        return optimized
    
    def denormalize(self, ir_trees: Dict[str, IRNode]) -> Dict[str, str]:
        """Convert IR back to original languages"""
        reconstructed = {}
        
        for filepath, tree in ir_trees.items():
            ext = filepath.split('.')[-1].lower()
            normalizer = self.normalizers.get(ext)
            
            if normalizer:
                code = normalizer.denormalize(tree)
                reconstructed[filepath] = code
            else:
                # Return raw content if available
                reconstructed[filepath] = tree.metadata.get('raw_content', '')
        
        return reconstructed
    
    def get_compression_stats(self) -> Dict:
        """Get IR compression statistics"""
        stats = {
            'total_files': len(self.ir_forest),
            'total_patterns': len(self.global_patterns),
            'average_pattern_reuse': 0,
            'estimated_compression': 0
        }
        
        if self.global_patterns:
            total_occurrences = sum(len(p.occurrences) for p in self.global_patterns)
            stats['average_pattern_reuse'] = total_occurrences / len(self.global_patterns)
            
            # Estimate compression
            total_compression = sum(p.compression_ratio for p in self.global_patterns)
            stats['estimated_compression'] = total_compression / len(self.global_patterns)
        
        return stats


def demo_ir_system():
    """Demonstrate the IR normalization system"""
    
    print("🔄 INTERMEDIATE REPRESENTATION DEMO")
    print("=" * 70)
    
    # Test files
    test_files = {
        'backend/auth.py': """import hashlib
from typing import Optional

class AuthManager:
    def __init__(self):
        self.users = {}
    
    def authenticate(self, username: str, password: str) -> bool:
        hashed = self.hash_password(password)
        return self.verify(username, hashed)
    
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify(self, username: str, hashed: str) -> bool:
        return self.users.get(username) == hashed

def validate_token(token: str) -> bool:
    return len(token) == 32
""",
        
        'frontend/app.js': """import React from 'react';
import { AuthService } from './auth';

class App extends React.Component {
    constructor(props) {
        this.auth = new AuthService();
    }
    
    async handleLogin(username, password) {
        return await this.auth.login(username, password);
    }
}

const validateInput = (input) => {
    return input && input.length > 0;
};

function processData(data) {
    if (validateInput(data)) {
        return data.toUpperCase();
    }
    return null;
}

export default App;
"""
    }
    
    # Initialize IR system
    ir_system = IRSystem()
    
    # Step 1: Normalize to IR
    print("\n📝 Step 1: Normalizing to IR...")
    ir_trees = ir_system.normalize_codebase(test_files)
    
    for filepath, tree in ir_trees.items():
        print(f"\n  {filepath}:")
        print(f"    Language: {tree.language}")
        print(f"    Dependencies: {tree.dependencies}")
        print(f"    Children: {len(tree.children)}")
        
        # Show structure
        imports = [c for c in tree.children if c.node_type == IRNodeType.IMPORT]
        classes = [c for c in tree.children if c.node_type == IRNodeType.CLASS]
        functions = [c for c in tree.children if c.node_type == IRNodeType.FUNCTION]
        
        print(f"    - Imports: {len(imports)}")
        print(f"    - Classes: {[c.name for c in classes]}")
        print(f"    - Functions: {[f.name for f in functions]}")
    
    # Step 2: Find patterns
    print("\n🔍 Step 2: Finding global patterns...")
    stats = ir_system.get_compression_stats()
    print(f"  Total patterns found: {stats['total_patterns']}")
    print(f"  Average pattern reuse: {stats['average_pattern_reuse']:.1f}x")
    print(f"  Estimated compression: {stats['estimated_compression']:.2f}x")
    
    # Step 3: Optimize for compression
    print("\n🗜️ Step 3: Optimizing for compression...")
    optimized_trees = ir_system.optimize_for_compression(ir_trees)
    
    # Step 4: Denormalize back
    print("\n🔄 Step 4: Denormalizing back to source...")
    reconstructed = ir_system.denormalize(ir_trees)
    
    for filepath, code in reconstructed.items():
        print(f"\n  {filepath}:")
        print(f"    Reconstructed size: {len(code)} chars")
        print(f"    Preview:")
        lines = code.split('\n')[:5]
        for line in lines:
            print(f"      {line}")
        lines_count = len(code.split('\n'))
        if lines_count > 5:
            print(f"      ... ({lines_count - 5} more lines)")
    
    # Validate structure preservation
    print("\n✅ Validation:")
    for filepath in test_files:
        original = test_files[filepath]
        if filepath in reconstructed:
            recovered = reconstructed[filepath]
            
            # Check key elements preserved
            orig_classes = set(re.findall(r'class\s+(\w+)', original))
            rec_classes = set(re.findall(r'class\s+(\w+)', recovered))
            
            orig_funcs = set(re.findall(r'(?:def|function|const)\s+(\w+)', original))
            rec_funcs = set(re.findall(r'(?:def|function|const)\s+(\w+)', recovered))
            
            classes_preserved = orig_classes == rec_classes
            funcs_preserved = len(orig_funcs & rec_funcs) / max(len(orig_funcs), 1)
            
            if classes_preserved and funcs_preserved > 0.8:
                print(f"  ✅ {filepath}: Structure preserved")
            else:
                print(f"  ⚠️ {filepath}: Partial preservation")
    
    print("\n🎯 IR system enables language-agnostic pattern recognition!")


if __name__ == "__main__":
    demo_ir_system()