"""
Context-Aware Compression for Context Amplification
Compression strategy changes based on query context
"""

import re
from typing import Dict, List, Tuple, Optional
from enum import Enum

class QueryIntent(Enum):
    """Types of query intents"""
    DEBUGGING = "debugging"
    ARCHITECTURE = "architecture" 
    IMPLEMENTATION = "implementation"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    REFACTORING = "refactoring"
    PERFORMANCE = "performance"
    SECURITY = "security"
    GENERAL = "general"

class ContextAwareCompression:
    """
    Adapt compression strategy based on the query context
    """
    
    def __init__(self):
        self.intent_patterns = self.load_intent_patterns()
        self.compression_strategies = {
            QueryIntent.DEBUGGING: self.debug_compression,
            QueryIntent.ARCHITECTURE: self.architecture_compression,
            QueryIntent.IMPLEMENTATION: self.implementation_compression,
            QueryIntent.TESTING: self.testing_compression,
            QueryIntent.DOCUMENTATION: self.documentation_compression,
            QueryIntent.REFACTORING: self.refactoring_compression,
            QueryIntent.PERFORMANCE: self.performance_compression,
            QueryIntent.SECURITY: self.security_compression,
            QueryIntent.GENERAL: self.general_compression
        }
    
    def load_intent_patterns(self) -> Dict:
        """Load patterns for detecting query intent"""
        return {
            QueryIntent.DEBUGGING: [
                r'\berror\b', r'\bbug\b', r'\bfix\b', r'\bissue\b', 
                r'\bcrash\b', r'\bfail', r'\bexception\b', r'\btrace',
                r'not working', r"doesn't work", r'broken'
            ],
            QueryIntent.ARCHITECTURE: [
                r'\barchitecture\b', r'\bstructure\b', r'\bdesign\b',
                r'\bpattern\b', r'\bdiagram\b', r'\boverview\b',
                r'how.*organized', r'high.level'
            ],
            QueryIntent.IMPLEMENTATION: [
                r'\bimplement\b', r'\bcode\b', r'\bfunction\b',
                r'\bmethod\b', r'\balgorithm\b', r'how.*work',
                r'logic', r'detail'
            ],
            QueryIntent.TESTING: [
                r'\btest\b', r'\bunit\b', r'\bintegration\b',
                r'\bcoverage\b', r'\bassert', r'\bmock\b',
                r'verify', r'validate'
            ],
            QueryIntent.DOCUMENTATION: [
                r'\bdoc\b', r'\bcomment\b', r'\bexplain\b',
                r'\bdescribe\b', r'\bREADME\b', r'what.*does',
                r'usage', r'example'
            ],
            QueryIntent.REFACTORING: [
                r'\brefactor\b', r'\bimprove\b', r'\boptimize\b',
                r'\bclean\b', r'\breorganize\b', r'make.*better',
                r'simplify', r'reduce'
            ],
            QueryIntent.PERFORMANCE: [
                r'\bperformance\b', r'\bslow\b', r'\bfast\b',
                r'\boptimiz', r'\befficient\b', r'\bspeed\b',
                r'latency', r'throughput'
            ],
            QueryIntent.SECURITY: [
                r'\bsecurity\b', r'\bvulnerab', r'\bauth',
                r'\bpermission\b', r'\baccess\b', r'\btoken\b',
                r'password', r'encrypt'
            ]
        }
    
    def detect_intent(self, query: str) -> QueryIntent:
        """Detect the intent of a query"""
        query_lower = query.lower()
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = sum(1 for pattern in patterns if re.search(pattern, query_lower))
            if score > 0:
                intent_scores[intent] = score
        
        if intent_scores:
            # Return intent with highest score
            return max(intent_scores, key=intent_scores.get)
        
        return QueryIntent.GENERAL
    
    def debug_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for debugging context
        Preserve error handling and logging
        20x compression with debug info intact
        """
        preserved = []
        compressed = []
        
        lines = code.split('\n')
        for i, line in enumerate(lines):
            # Preserve error-related code
            if any(keyword in line.lower() for keyword in 
                   ['try:', 'except', 'raise', 'error', 'log', 'debug', 'trace', 'assert']):
                preserved.append(f"L{i+1}: {line}")
            # Compress other code
            elif line.strip() and not line.strip().startswith('#'):
                # Only keep function/class signatures
                if re.match(r'^(def|class)\s+', line.strip()):
                    compressed.append(f"@sig:L{i+1}:{line.strip()[:50]}")
        
        result = '\n'.join(preserved + compressed)
        
        return result, {
            'strategy': 'debug',
            'preserved_lines': len(preserved),
            'compressed_lines': len(compressed),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'error handling, logging, assertions'
        }
    
    def architecture_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for architectural overview
        Preserve structure, compress implementation
        100x compression for architectural view
        """
        structure_elements = []
        
        # Extract high-level structure
        imports = re.findall(r'^(?:import|from)\s+[^\n]+', code, re.MULTILINE)
        classes = re.findall(r'^class\s+(\w+)(?:\([^)]*\))?:', code, re.MULTILINE)
        functions = re.findall(r'^def\s+(\w+)\s*\([^)]*\):', code, re.MULTILINE)
        
        # Build compressed representation
        if imports:
            # Group imports by type
            structure_elements.append(f"@imports:[{len(imports)} imports]")
        
        if classes:
            class_info = []
            for class_name in classes:
                # Find methods in class
                class_pattern = rf'class\s+{class_name}.*?(?=\nclass|\Z)'
                class_match = re.search(class_pattern, code, re.DOTALL)
                if class_match:
                    methods = re.findall(r'def\s+(\w+)', class_match.group())
                    class_info.append(f"{class_name}({len(methods)}methods)")
            
            structure_elements.append(f"@classes:[{', '.join(class_info[:5])}]")
        
        if functions:
            # Only top-level functions
            structure_elements.append(f"@functions:[{', '.join(functions[:8])}]")
        
        # Add relationships/dependencies
        # Simple heuristic: look for instantiations
        instantiations = re.findall(r'(\w+)\s*=\s*(\w+)\(', code)
        if instantiations:
            deps = [f"{var}:{cls}" for var, cls in instantiations[:5] if cls in classes]
            if deps:
                structure_elements.append(f"@dependencies:[{', '.join(deps)}]")
        
        result = '\n'.join(structure_elements)
        
        return result, {
            'strategy': 'architecture',
            'classes': len(classes),
            'functions': len(functions),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'class names, method signatures, imports'
        }
    
    def implementation_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for implementation details
        Preserve logic, compress boilerplate
        30x compression for implementation focus
        """
        preserved = []
        compressed = []
        
        # Identify business logic vs boilerplate
        lines = code.split('\n')
        in_function = False
        function_depth = 0
        
        for line in lines:
            stripped = line.strip()
            
            # Track function boundaries
            if stripped.startswith('def '):
                in_function = True
                function_depth = 0
                preserved.append(line)  # Keep function signature
            elif in_function:
                # Count indentation to track nesting
                indent = len(line) - len(line.lstrip())
                
                # Preserve core logic indicators
                if any(pattern in stripped for pattern in 
                       ['if ', 'for ', 'while ', 'return ', 'yield ', '=', '(', 'algorithm']):
                    preserved.append(line)
                # Compress boilerplate
                elif stripped.startswith(('import ', 'from ', '#', '"""', "'''")):
                    compressed.append(f"@boilerplate:{stripped[:20]}...")
                elif not stripped:
                    continue  # Skip empty lines
                else:
                    # Keep first level of function, compress deep nesting
                    if indent <= 8:  # Assuming 4-space indent, keep 2 levels
                        preserved.append(line)
                    else:
                        compressed.append(f"@nested:{indent}:{stripped[:30]}...")
        
        result = '\n'.join(preserved) + '\n' + f"@compressed:[{len(compressed)} lines]"
        
        return result, {
            'strategy': 'implementation',
            'preserved_lines': len(preserved),
            'compressed_lines': len(compressed),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'business logic, algorithms, control flow'
        }
    
    def testing_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for test context
        Preserve test names and assertions
        15x compression for test overview
        """
        test_elements = []
        
        # Extract test structure
        test_functions = re.findall(r'def\s+(test_\w+)\([^)]*\):', code)
        test_classes = re.findall(r'class\s+(Test\w+)', code)
        assertions = re.findall(r'assert\s+([^\n]+)', code)
        fixtures = re.findall(r'@(?:pytest\.)?fixture', code)
        
        # Build compressed representation
        if test_classes:
            test_elements.append(f"@test_classes:[{', '.join(test_classes)}]")
        
        if test_functions:
            # Group by test type if possible
            unit_tests = [t for t in test_functions if 'unit' in t.lower()]
            integration_tests = [t for t in test_functions if 'integration' in t.lower()]
            other_tests = [t for t in test_functions if t not in unit_tests + integration_tests]
            
            if unit_tests:
                test_elements.append(f"@unit_tests:[{len(unit_tests)} tests]")
            if integration_tests:
                test_elements.append(f"@integration_tests:[{len(integration_tests)} tests]")
            if other_tests:
                test_elements.append(f"@other_tests:[{', '.join(other_tests[:5])}]")
        
        if assertions:
            # Categorize assertions
            equality = sum(1 for a in assertions if '==' in a)
            exceptions = sum(1 for a in assertions if 'raises' in a.lower())
            test_elements.append(f"@assertions:[total:{len(assertions)}, equality:{equality}, exceptions:{exceptions}]")
        
        if fixtures:
            test_elements.append(f"@fixtures:[{len(fixtures)} fixtures]")
        
        result = '\n'.join(test_elements)
        
        return result, {
            'strategy': 'testing',
            'test_functions': len(test_functions),
            'test_classes': len(test_classes),
            'assertions': len(assertions),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'test names, assertions, fixtures'
        }
    
    def documentation_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for documentation context
        Preserve docstrings and comments
        10x compression keeping docs
        """
        doc_elements = []
        code_summary = []
        
        # Extract documentation
        docstrings = re.findall(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'', code)
        comments = re.findall(r'#[^\n]*', code)
        
        # Process docstrings
        for i, doc in enumerate(docstrings):
            # Extract first line as summary
            lines = doc.strip('"""').strip("'''").split('\n')
            summary = lines[0].strip() if lines else ""
            doc_elements.append(f"@docstring{i}:[{summary[:80]}...]")
        
        # Group comments by type
        todo_comments = [c for c in comments if 'TODO' in c or 'FIXME' in c]
        type_hints = [c for c in comments if 'type:' in c or '->' in c]
        other_comments = [c for c in comments if c not in todo_comments + type_hints]
        
        if todo_comments:
            doc_elements.append(f"@todos:[{len(todo_comments)} items]")
        if type_hints:
            doc_elements.append(f"@type_hints:[{len(type_hints)} hints]")
        if other_comments:
            doc_elements.append(f"@comments:[{len(other_comments)} lines]")
        
        # Add code structure summary
        classes = len(re.findall(r'^class\s+', code, re.MULTILINE))
        functions = len(re.findall(r'^def\s+', code, re.MULTILINE))
        code_summary.append(f"@code_structure:[{classes} classes, {functions} functions]")
        
        result = '\n'.join(doc_elements + code_summary)
        
        return result, {
            'strategy': 'documentation',
            'docstrings': len(docstrings),
            'comments': len(comments),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'docstrings, comments, type hints'
        }
    
    def refactoring_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for refactoring context
        Identify code smells and patterns
        25x compression focusing on structure
        """
        refactor_hints = []
        
        lines = code.split('\n')
        
        # Identify potential refactoring opportunities
        long_functions = []
        deep_nesting = []
        duplicate_patterns = {}
        
        current_function = None
        function_lines = 0
        max_indent = 0
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            indent = len(line) - len(line.lstrip())
            
            # Track function length
            if stripped.startswith('def '):
                if current_function and function_lines > 50:
                    long_functions.append((current_function, function_lines))
                current_function = re.search(r'def\s+(\w+)', stripped).group(1)
                function_lines = 0
                max_indent = 0
            elif current_function:
                function_lines += 1
                max_indent = max(max_indent, indent)
                if max_indent > 16:  # 4 levels of nesting
                    deep_nesting.append((current_function, max_indent))
            
            # Find duplicate patterns (simplified)
            if len(stripped) > 20:
                pattern_hash = hash(stripped[:20])
                if pattern_hash in duplicate_patterns:
                    duplicate_patterns[pattern_hash].append(i)
                else:
                    duplicate_patterns[pattern_hash] = [i]
        
        # Build refactoring summary
        if long_functions:
            refactor_hints.append(f"@long_functions:[{', '.join(f[0] for f in long_functions[:3])}]")
        
        if deep_nesting:
            refactor_hints.append(f"@deep_nesting:[{', '.join(f[0] for f in deep_nesting[:3])}]")
        
        duplicates = [(k, v) for k, v in duplicate_patterns.items() if len(v) > 2]
        if duplicates:
            refactor_hints.append(f"@duplicate_patterns:[{len(duplicates)} patterns]")
        
        # Add code metrics
        refactor_hints.append(f"@metrics:[lines:{len(lines)}, functions:{len(re.findall(r'^def ', code, re.MULTILINE))}]")
        
        result = '\n'.join(refactor_hints)
        
        return result, {
            'strategy': 'refactoring',
            'long_functions': len(long_functions),
            'deep_nesting': len(deep_nesting),
            'duplicates': len(duplicates),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'code smells, duplicate patterns, complexity'
        }
    
    def performance_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for performance analysis
        Focus on loops, algorithms, data structures
        20x compression keeping performance-critical code
        """
        perf_elements = []
        
        # Identify performance-critical patterns
        loops = re.findall(r'(for\s+.+:|while\s+.+:)', code)
        list_comprehensions = re.findall(r'\[.+for.+in.+\]', code)
        recursion = re.findall(r'def\s+(\w+).*\n.*\1\(', code, re.DOTALL)
        
        # Data structure usage
        data_structures = {
            'lists': len(re.findall(r'\[.*\]', code)),
            'dicts': len(re.findall(r'\{.*:.*\}', code)),
            'sets': len(re.findall(r'set\(|\{.*\}', code))
        }
        
        # Algorithm indicators
        sorting = len(re.findall(r'\.sort\(|sorted\(', code))
        searching = len(re.findall(r'\.find\(|\.index\(|in\s+', code))
        
        # Build performance summary
        if loops:
            perf_elements.append(f"@loops:[{len(loops)} loops]")
        if list_comprehensions:
            perf_elements.append(f"@comprehensions:[{len(list_comprehensions)}]")
        if recursion:
            perf_elements.append(f"@recursive_functions:[{', '.join(recursion)}]")
        
        perf_elements.append(f"@data_structures:[lists:{data_structures['lists']}, dicts:{data_structures['dicts']}]")
        
        if sorting:
            perf_elements.append(f"@sorting_operations:[{sorting}]")
        if searching:
            perf_elements.append(f"@search_operations:[{searching}]")
        
        result = '\n'.join(perf_elements)
        
        return result, {
            'strategy': 'performance',
            'loops': len(loops),
            'recursion': len(recursion),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'loops, algorithms, data structures'
        }
    
    def security_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Compression for security analysis
        Preserve auth, validation, sensitive operations
        15x compression keeping security-critical code
        """
        security_elements = []
        
        # Security-related patterns
        auth_patterns = re.findall(r'(auth|login|permission|token|session)', code, re.IGNORECASE)
        validation = re.findall(r'(validat|sanitiz|escap)', code, re.IGNORECASE)
        crypto = re.findall(r'(encrypt|decrypt|hash|salt|key)', code, re.IGNORECASE)
        
        # Input handling
        user_input = re.findall(r'(request\.|input\(|argv|getenv)', code)
        sql_queries = re.findall(r'(SELECT|INSERT|UPDATE|DELETE|execute\()', code, re.IGNORECASE)
        
        # Build security summary
        if auth_patterns:
            security_elements.append(f"@authentication:[{len(set(auth_patterns))} patterns]")
        if validation:
            security_elements.append(f"@validation:[{len(validation)} checks]")
        if crypto:
            security_elements.append(f"@cryptography:[{len(set(crypto))} operations]")
        if user_input:
            security_elements.append(f"@user_input:[{len(user_input)} points]")
        if sql_queries:
            security_elements.append(f"@database:[{len(sql_queries)} queries]")
        
        # Extract actual security code
        security_lines = []
        for i, line in enumerate(code.split('\n')):
            if any(pattern in line.lower() for pattern in 
                   ['password', 'secret', 'key', 'token', 'auth', 'permission']):
                security_lines.append(f"L{i+1}: {line.strip()[:80]}")
        
        if security_lines:
            security_elements.append(f"@sensitive_code:[{len(security_lines)} lines]")
        
        result = '\n'.join(security_elements)
        
        return result, {
            'strategy': 'security',
            'auth_patterns': len(auth_patterns),
            'validation': len(validation),
            'sensitive_lines': len(security_lines),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'authentication, validation, cryptography'
        }
    
    def general_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Default balanced compression
        10x compression with balanced preservation
        """
        # Use a balanced approach
        lines = code.split('\n')
        
        # Keep important structural elements
        important_lines = []
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in 
                   ['class ', 'def ', 'import ', 'from ', 'return ', 'raise ']):
                important_lines.append(f"L{i+1}: {line.strip()[:100]}")
        
        # Create summary
        summary = f"@general:[{len(lines)} lines, {len(important_lines)} important]"
        
        result = summary + '\n' + '\n'.join(important_lines[:50])  # Limit to 50 lines
        
        return result, {
            'strategy': 'general',
            'total_lines': len(lines),
            'preserved_lines': len(important_lines),
            'compression_ratio': len(code) / len(result) if result else 1.0,
            'focus': 'balanced preservation'
        }
    
    def apply_context_aware_compression(self, code: str, query: str) -> Tuple[str, Dict]:
        """
        Apply compression based on query context
        """
        # Detect intent
        intent = self.detect_intent(query)
        
        # Select and apply appropriate strategy
        strategy = self.compression_strategies.get(intent, self.general_compression)
        compressed, info = strategy(code)
        
        # Add context information
        info['detected_intent'] = intent.value
        info['query'] = query[:100]
        
        return compressed, info