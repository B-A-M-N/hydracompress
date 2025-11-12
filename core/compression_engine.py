import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import re
import ast
from dataclasses import dataclass
from enum import Enum

class ContentType(Enum):
    CODE = "code"
    DOCUMENTATION = "documentation"
    DATA = "data"
    CONFIGURATION = "configuration"

@dataclass
class CompressionUnit:
    content: str
    content_type: ContentType
    semantic_weight: float
    dependencies: List[str]
    is_essential: bool
    compression_ratio: float = 1.0

class DynamicCompressionEngine:
    """Analyze and compress content based on semantic importance"""
    
    def __init__(self):
        self.compression_rules = self._init_compression_rules()
        self.semantic_patterns = self._init_semantic_patterns()
    
    def _init_compression_rules(self) -> Dict:
        """Initialize compression rules for different content types"""
        return {
            ContentType.CODE: {
                "preserve": ["function_definitions", "class_definitions", "critical_logic"],
                "compress": ["comments", "docstrings", "whitespace"],
                "remove": ["debug_statements", "unused_imports"]
            },
            ContentType.DOCUMENTATION: {
                "preserve": ["headers", "key_concepts", "examples"],
                "compress": ["verbose_descriptions", "redundant_info"],
                "remove": ["metadata", "formatting"]
            },
            ContentType.DATA: {
                "preserve": ["schema", "critical_values"],
                "compress": ["repetitive_patterns", "verbose_formats"],
                "remove": ["comments", "whitespace"]
            },
            ContentType.CONFIGURATION: {
                "preserve": ["active_settings", "critical_params"],
                "compress": ["defaults", "comments"],
                "remove": ["disabled_features", "deprecated_options"]
            }
        }
    
    def _init_semantic_patterns(self) -> Dict:
        """Initialize patterns for semantic analysis"""
        return {
            "function_definition": r"def\s+(\w+)\s*\([^)]*\):",
            "class_definition": r"class\s+(\w+)(?:\([^)]*\))?:",
            "import_statement": r"(?:from\s+[\w.]+\s+)?import\s+.+",
            "control_flow": r"(?:if|elif|else|for|while|try|except|finally|with)\s*.*:",
            "assignment": r"(\w+)\s*=\s*.+",
            "function_call": r"(\w+)\s*\([^)]*\)",
            "decorator": r"@[\w.]+(?:\([^)]*\))?",
            "comment": r"#.*$|'''[\s\S]*?'''|\"\"\"[\s\S]*?\"\"\""
        }
    
    def analyze_content(self, content: str) -> Dict[str, Any]:
        """Analyze content structure and dependencies"""
        analysis = {
            "content_type": self._detect_content_type(content),
            "structure": {},
            "dependencies": [],
            "semantic_blocks": [],
            "importance_scores": {}
        }
        
        # Detect language and structure
        if analysis["content_type"] == ContentType.CODE:
            analysis["structure"] = self._analyze_code_structure(content)
            analysis["dependencies"] = self._extract_dependencies(content)
        
        # Split into semantic blocks
        analysis["semantic_blocks"] = self._create_semantic_blocks(content)
        
        # Calculate importance scores
        for i, block in enumerate(analysis["semantic_blocks"]):
            analysis["importance_scores"][i] = self._calculate_importance(block, analysis)
        
        return analysis
    
    def _detect_content_type(self, content: str) -> ContentType:
        """Detect the type of content"""
        # Simple heuristics - can be enhanced
        code_indicators = ["def ", "class ", "import ", "function ", "=>", "const ", "let ", "var "]
        doc_indicators = ["#", "##", "###", "```", "Documentation", "README"]
        config_indicators = [".json", ".yaml", ".yml", ".config", ".env", "="]
        
        code_score = sum(1 for indicator in code_indicators if indicator in content)
        doc_score = sum(1 for indicator in doc_indicators if indicator in content)
        config_score = sum(1 for indicator in config_indicators if indicator in content)
        
        scores = {
            ContentType.CODE: code_score,
            ContentType.DOCUMENTATION: doc_score,
            ContentType.CONFIGURATION: config_score,
            ContentType.DATA: 1  # Default
        }
        
        return max(scores, key=scores.get)
    
    def _analyze_code_structure(self, content: str) -> Dict:
        """Analyze code structure"""
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "global_vars": [],
            "complexity": 0
        }
        
        lines = content.split('\n')
        for line in lines:
            # Find functions
            func_match = re.search(self.semantic_patterns["function_definition"], line)
            if func_match:
                structure["functions"].append(func_match.group(1))
            
            # Find classes
            class_match = re.search(self.semantic_patterns["class_definition"], line)
            if class_match:
                structure["classes"].append(class_match.group(1))
            
            # Find imports
            import_match = re.search(self.semantic_patterns["import_statement"], line)
            if import_match:
                structure["imports"].append(import_match.group(0))
            
            # Calculate complexity (simplified)
            if re.search(self.semantic_patterns["control_flow"], line):
                structure["complexity"] += 1
        
        return structure
    
    def _extract_dependencies(self, content: str) -> List[str]:
        """Extract code dependencies"""
        dependencies = []
        
        # Extract imports
        import_pattern = re.compile(self.semantic_patterns["import_statement"], re.MULTILINE)
        imports = import_pattern.findall(content)
        
        for imp in imports:
            # Parse import statement
            if "from" in imp:
                module = re.search(r"from\s+([\w.]+)", imp)
                if module:
                    dependencies.append(module.group(1))
            else:
                module = re.search(r"import\s+([\w.]+)", imp)
                if module:
                    dependencies.append(module.group(1))
        
        return list(set(dependencies))
    
    def _create_semantic_blocks(self, content: str) -> List[str]:
        """Split content into semantic blocks"""
        blocks = []
        
        # For code, split by function/class definitions
        if self._detect_content_type(content) == ContentType.CODE:
            # Try to parse as Python AST
            try:
                tree = ast.parse(content)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                        start_line = node.lineno - 1
                        end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 1
                        block = '\n'.join(content.split('\n')[start_line:end_line])
                        blocks.append(block)
            except:
                # Fallback to line-based splitting
                blocks = self._split_by_paragraphs(content)
        else:
            blocks = self._split_by_paragraphs(content)
        
        return blocks if blocks else [content]
    
    def _split_by_paragraphs(self, content: str, min_size: int = 100) -> List[str]:
        """Split content by paragraphs or logical sections"""
        paragraphs = content.split('\n\n')
        blocks = []
        current_block = ""
        
        for para in paragraphs:
            if len(current_block) + len(para) < min_size:
                current_block += para + "\n\n"
            else:
                if current_block:
                    blocks.append(current_block.strip())
                current_block = para + "\n\n"
        
        if current_block:
            blocks.append(current_block.strip())
        
        return blocks
    
    def _calculate_importance(self, block: str, analysis: Dict) -> float:
        """Calculate semantic importance of a block"""
        importance = 0.5  # Base importance
        
        # Check for essential patterns
        essential_patterns = [
            r"def\s+__init__",  # Constructors
            r"class\s+\w+",      # Class definitions
            r"def\s+main",       # Main functions
            r"@\w+",             # Decorators
            r"raise\s+",         # Error handling
            r"return\s+",        # Return statements
        ]
        
        for pattern in essential_patterns:
            if re.search(pattern, block):
                importance += 0.1
        
        # Check for dependencies
        for dep in analysis.get("dependencies", []):
            if dep in block:
                importance += 0.05
        
        # Adjust based on complexity
        complexity = analysis.get("structure", {}).get("complexity", 0)
        if complexity > 5:
            importance += 0.1
        
        return min(importance, 1.0)
    
    def compress(self, content: str, target_ratio: float = 0.3) -> CompressionUnit:
        """Compress content to target ratio while preserving semantics"""
        analysis = self.analyze_content(content)
        content_type = analysis["content_type"]
        
        # Sort blocks by importance
        blocks = analysis["semantic_blocks"]
        importance_scores = analysis["importance_scores"]
        
        sorted_blocks = sorted(
            enumerate(blocks),
            key=lambda x: importance_scores.get(x[0], 0),
            reverse=True
        )
        
        # Select blocks to keep based on target ratio
        target_size = int(len(content) * target_ratio)
        compressed_content = []
        current_size = 0
        
        for idx, block in sorted_blocks:
            block_compressed = self._compress_block(block, content_type)
            if current_size + len(block_compressed) <= target_size:
                compressed_content.append((idx, block_compressed))
                current_size += len(block_compressed)
            elif current_size < target_size * 0.9:  # Allow slight underrun
                # Truncate block to fit
                remaining_size = target_size - current_size
                truncated = block_compressed[:remaining_size]
                compressed_content.append((idx, truncated))
                break
        
        # Reconstruct in original order
        compressed_content.sort(key=lambda x: x[0])
        final_content = "\n".join([block for _, block in compressed_content])
        
        return CompressionUnit(
            content=final_content,
            content_type=content_type,
            semantic_weight=np.mean(list(importance_scores.values())),
            dependencies=analysis["dependencies"],
            is_essential=True,
            compression_ratio=len(final_content) / len(content)
        )
    
    def _compress_block(self, block: str, content_type: ContentType) -> str:
        """Apply compression rules to a block"""
        compressed = block
        rules = self.compression_rules.get(content_type, {})
        
        # Remove elements marked for removal
        if "remove" in rules:
            if "comments" in rules["remove"]:
                compressed = re.sub(self.semantic_patterns["comment"], "", compressed)
            if "whitespace" in rules["remove"]:
                compressed = re.sub(r'\s+', ' ', compressed)
            if "debug_statements" in rules["remove"]:
                compressed = re.sub(r'print\([^)]*\)', '', compressed)
                compressed = re.sub(r'console\.log\([^)]*\)', '', compressed)
        
        # Compress elements marked for compression
        if "compress" in rules:
            if "docstrings" in rules["compress"]:
                # Keep only first line of docstrings
                compressed = re.sub(r'"""[\s\S]*?"""', '"""..."""', compressed)
                compressed = re.sub(r"'''[\s\S]*?'''", "'''...'''", compressed)
        
        return compressed.strip()
    
    def decompress(self, compressed_unit: CompressionUnit, 
                  ground_truth: Optional[str] = None) -> str:
        """Attempt to reconstruct original content"""
        if ground_truth:
            # Use ground truth to fill in compressed parts
            return self._reconstruct_with_ground_truth(compressed_unit, ground_truth)
        
        # Basic decompression without ground truth
        return compressed_unit.content
    
    def _reconstruct_with_ground_truth(self, compressed: CompressionUnit, 
                                      ground_truth: str) -> str:
        """Reconstruct using ground truth as reference"""
        # This is a simplified reconstruction
        # In practice, you'd use more sophisticated alignment algorithms
        return ground_truth  # Placeholder