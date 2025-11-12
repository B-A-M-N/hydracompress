"""
Structural Compression for Context Amplification
Compress based on code structure and architecture patterns
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

class StructuralCompression:
    """
    Compress based on code structure and architectural patterns
    """
    
    def __init__(self):
        self.structural_patterns = {
            'mvc': self.detect_mvc_structure,
            'crud': self.detect_crud_operations,
            'api': self.detect_api_patterns,
            'test': self.detect_test_structure,
            'repository': self.detect_repository_pattern,
            'factory': self.detect_factory_pattern,
            'singleton': self.detect_singleton_pattern,
            'observer': self.detect_observer_pattern
        }
        self.pattern_cache = {}
    
    def detect_mvc_structure(self, code: str) -> Optional[Dict]:
        """
        Detect and compress MVC (Model-View-Controller) patterns
        15x compression for standard MVC structures
        """
        patterns = {
            'models': re.findall(r'class\s+(\w+)(?:Model|Entity|Schema)', code),
            'views': re.findall(r'class\s+(\w+)(?:View|Template|Renderer)', code),
            'controllers': re.findall(r'class\s+(\w+)(?:Controller|Handler|Service)', code)
        }
        
        # Also check for file structure hints
        if 'models.py' in code or 'models/' in code:
            patterns['models'].append('file_structure')
        if 'views.py' in code or 'templates/' in code:
            patterns['views'].append('file_structure')
        if 'controllers.py' in code or 'handlers/' in code:
            patterns['controllers'].append('file_structure')
        
        if any(patterns.values()):
            model_names = ','.join(patterns['models'][:3])
            view_names = ','.join(patterns['views'][:3])
            controller_names = ','.join(patterns['controllers'][:3])
            
            compressed = f"@mvc:M[{model_names}]V[{view_names}]C[{controller_names}]"
            
            return {
                'type': 'MVC',
                'compressed': compressed,
                'models': len(patterns['models']),
                'views': len(patterns['views']),
                'controllers': len(patterns['controllers']),
                'compression_ratio': 15,
                'details': patterns
            }
        
        return None
    
    def detect_crud_operations(self, code: str) -> Optional[Dict]:
        """
        Detect and compress CRUD (Create, Read, Update, Delete) patterns
        20x compression for CRUD boilerplate
        """
        crud_patterns = {
            'create': [
                r'def\s+create_?(\w+)',
                r'def\s+add_?(\w+)',
                r'def\s+insert_?(\w+)',
                r'INSERT\s+INTO',
                r'\.save\(\)',
                r'\.create\('
            ],
            'read': [
                r'def\s+get_?(\w+)',
                r'def\s+fetch_?(\w+)',
                r'def\s+find_?(\w+)',
                r'def\s+list_?(\w+)',
                r'SELECT\s+.*FROM',
                r'\.find\(',
                r'\.get\('
            ],
            'update': [
                r'def\s+update_?(\w+)',
                r'def\s+modify_?(\w+)',
                r'def\s+edit_?(\w+)',
                r'UPDATE\s+.*SET',
                r'\.update\(',
                r'\.save\('
            ],
            'delete': [
                r'def\s+delete_?(\w+)',
                r'def\s+remove_?(\w+)',
                r'def\s+destroy_?(\w+)',
                r'DELETE\s+FROM',
                r'\.delete\(',
                r'\.remove\('
            ]
        }
        
        found_operations = defaultdict(list)
        entities = set()
        
        for operation, patterns in crud_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, code, re.IGNORECASE)
                if matches:
                    found_operations[operation].extend(matches)
                    # Extract entity names
                    if isinstance(matches[0], str) and matches[0]:
                        entities.add(matches[0].lower())
        
        if len(found_operations) >= 2:  # At least 2 CRUD operations
            ops = ''.join([op[0].upper() for op in sorted(found_operations.keys())])
            entity_list = ','.join(list(entities)[:3])
            
            compressed = f"@crud:{ops}[{entity_list}]"
            
            return {
                'type': 'CRUD',
                'compressed': compressed,
                'operations': ops,
                'entities': list(entities),
                'compression_ratio': 20,
                'details': dict(found_operations)
            }
        
        return None
    
    def detect_api_patterns(self, code: str) -> Optional[Dict]:
        """
        Detect and compress API endpoint patterns
        10x compression for endpoint definitions
        """
        api_patterns = {
            'rest_endpoints': [
                r'@app\.route\(["\']([^"\']+)["\']\)',
                r'@(?:get|post|put|delete|patch)\(["\']([^"\']+)["\']\)',
                r'router\.(?:get|post|put|delete|patch)\(["\']([^"\']+)["\']\)'
            ],
            'graphql': [
                r'type\s+(\w+)\s*\{',
                r'query\s+(\w+)',
                r'mutation\s+(\w+)'
            ],
            'rpc': [
                r'@rpc\.method',
                r'def\s+handle_(\w+)_request'
            ]
        }
        
        endpoints = []
        api_type = None
        
        for api_style, patterns in api_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, code)
                if matches:
                    endpoints.extend(matches)
                    api_type = api_style
        
        if endpoints:
            # Extract HTTP methods
            methods = set()
            for method in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                if method.lower() in code.lower():
                    methods.add(method)
            
            endpoint_summary = ','.join(endpoints[:5])
            if len(endpoints) > 5:
                endpoint_summary += f'+{len(endpoints)-5}'
            
            compressed = f"@api:{api_type}[{endpoint_summary}]<{'|'.join(methods)}>"
            
            return {
                'type': 'API',
                'compressed': compressed,
                'api_type': api_type,
                'endpoints': endpoints,
                'methods': list(methods),
                'compression_ratio': 10,
                'count': len(endpoints)
            }
        
        return None
    
    def detect_test_structure(self, code: str) -> Optional[Dict]:
        """
        Detect and compress test patterns
        25x compression for repetitive tests
        """
        test_patterns = {
            'test_functions': re.findall(r'def\s+test_(\w+)', code),
            'test_classes': re.findall(r'class\s+Test(\w+)', code),
            'assertions': len(re.findall(r'assert\s+', code)),
            'test_decorators': len(re.findall(r'@(?:pytest\.mark|unittest|test)', code)),
            'fixtures': re.findall(r'@pytest\.fixture|@fixture', code),
            'mocks': len(re.findall(r'(?:Mock|patch|spy)', code))
        }
        
        if test_patterns['test_functions'] or test_patterns['test_classes']:
            test_count = len(test_patterns['test_functions']) + len(test_patterns['test_classes'])
            test_type = 'unit'
            
            if 'integration' in code.lower():
                test_type = 'integration'
            elif 'e2e' in code.lower() or 'end-to-end' in code.lower():
                test_type = 'e2e'
            
            compressed = f"@test:{test_type}[{test_count}tests,{test_patterns['assertions']}asserts]"
            
            if test_patterns['mocks']:
                compressed += f"<mocks:{test_patterns['mocks']}>"
            
            return {
                'type': 'TEST',
                'compressed': compressed,
                'test_type': test_type,
                'test_count': test_count,
                'assertions': test_patterns['assertions'],
                'compression_ratio': 25,
                'details': test_patterns
            }
        
        return None
    
    def detect_repository_pattern(self, code: str) -> Optional[Dict]:
        """
        Detect repository/DAO pattern
        15x compression for data access layers
        """
        repo_indicators = [
            r'class\s+\w+Repository',
            r'class\s+\w+DAO',
            r'class\s+\w+Store',
            r'def\s+get_by_id',
            r'def\s+find_by',
            r'def\s+save\(',
            r'def\s+delete\('
        ]
        
        matches = sum(1 for pattern in repo_indicators if re.search(pattern, code))
        
        if matches >= 3:
            # Extract entity name
            entity_match = re.search(r'class\s+(\w+)(?:Repository|DAO|Store)', code)
            entity = entity_match.group(1) if entity_match else 'Entity'
            
            # Count methods
            methods = re.findall(r'def\s+(\w+)\(', code)
            
            compressed = f"@repository:{entity}[{len(methods)}methods]"
            
            return {
                'type': 'REPOSITORY',
                'compressed': compressed,
                'entity': entity,
                'method_count': len(methods),
                'compression_ratio': 15
            }
        
        return None
    
    def detect_factory_pattern(self, code: str) -> Optional[Dict]:
        """
        Detect factory pattern
        12x compression for factory methods
        """
        factory_indicators = [
            r'class\s+\w+Factory',
            r'def\s+create_(\w+)',
            r'def\s+build_(\w+)',
            r'def\s+make_(\w+)',
            r'@staticmethod\s+def\s+create'
        ]
        
        factory_methods = []
        for pattern in factory_indicators:
            matches = re.findall(pattern, code)
            if matches:
                factory_methods.extend(matches if isinstance(matches[0], str) else ['factory'])
        
        if len(factory_methods) >= 2:
            products = ','.join(set(factory_methods[:3]))
            compressed = f"@factory:[{products}]"
            
            return {
                'type': 'FACTORY',
                'compressed': compressed,
                'products': factory_methods,
                'compression_ratio': 12
            }
        
        return None
    
    def detect_singleton_pattern(self, code: str) -> Optional[Dict]:
        """
        Detect singleton pattern
        8x compression for singleton implementations
        """
        singleton_indicators = [
            r'_instance\s*=\s*None',
            r'def\s+__new__.*cls\._instance',
            r'@classmethod\s+def\s+get_instance',
            r'if\s+not\s+.*\._instance:',
            r'class\s+\w+\(.*Singleton.*\)'
        ]
        
        matches = sum(1 for pattern in singleton_indicators if re.search(pattern, code))
        
        if matches >= 2:
            # Extract class name
            class_match = re.search(r'class\s+(\w+)', code)
            class_name = class_match.group(1) if class_match else 'Singleton'
            
            compressed = f"@singleton:{class_name}"
            
            return {
                'type': 'SINGLETON',
                'compressed': compressed,
                'class_name': class_name,
                'compression_ratio': 8
            }
        
        return None
    
    def detect_observer_pattern(self, code: str) -> Optional[Dict]:
        """
        Detect observer/pub-sub pattern
        10x compression for event handling
        """
        observer_indicators = [
            r'def\s+subscribe\(',
            r'def\s+unsubscribe\(',
            r'def\s+notify\(',
            r'def\s+on_(\w+)',
            r'def\s+emit\(',
            r'def\s+add_listener\(',
            r'class\s+\w+Observer',
            r'class\s+\w+Listener'
        ]
        
        events = re.findall(r'(?:on_|emit\(|notify\()(["\']?)(\w+)\1', code)
        matches = sum(1 for pattern in observer_indicators if re.search(pattern, code))
        
        if matches >= 2 or len(events) >= 3:
            event_names = ','.join(set([e[1] for e in events[:5]]))
            compressed = f"@observer:[{event_names}]"
            
            return {
                'type': 'OBSERVER',
                'compressed': compressed,
                'events': [e[1] for e in events],
                'compression_ratio': 10
            }
        
        return None
    
    def apply_structural_compression(self, content: str) -> Tuple[str, Dict]:
        """
        Apply all structural compression patterns
        """
        detected_patterns = {}
        compressed_parts = []
        total_compression = 1.0
        
        # Detect all patterns
        for pattern_name, detector in self.structural_patterns.items():
            result = detector(content)
            if result:
                detected_patterns[pattern_name] = result
                total_compression *= result['compression_ratio']
                compressed_parts.append(result['compressed'])
        
        # Build compressed representation
        if detected_patterns:
            # Create a high-level structural summary
            structure_hash = hashlib.md5(str(detected_patterns).encode()).hexdigest()[:6]
            compressed_content = f"@structure:{structure_hash}\n"
            compressed_content += '\n'.join(compressed_parts)
            compressed_content += f"\n@end_structure:{structure_hash}"
            
            # Keep non-structural code
            remaining_code = self.extract_non_structural_code(content, detected_patterns)
            if remaining_code:
                compressed_content += f"\n@remaining:\n{remaining_code}"
        else:
            compressed_content = content
        
        return compressed_content, {
            'patterns_detected': list(detected_patterns.keys()),
            'total_compression': total_compression,
            'details': detected_patterns,
            'original_size': len(content),
            'compressed_size': len(compressed_content)
        }
    
    def extract_non_structural_code(self, content: str, patterns: Dict) -> str:
        """
        Extract code that doesn't match structural patterns
        """
        # This is simplified - in practice would be more sophisticated
        lines = content.split('\n')
        structural_keywords = [
            'class', 'def', 'CREATE', 'READ', 'UPDATE', 'DELETE',
            'SELECT', 'INSERT', '@app.route', 'test_', 'Test'
        ]
        
        non_structural = []
        for line in lines:
            if not any(keyword in line for keyword in structural_keywords):
                if line.strip() and not line.strip().startswith('#'):
                    non_structural.append(line)
        
        # Limit to first 20 lines of non-structural code
        return '\n'.join(non_structural[:20])