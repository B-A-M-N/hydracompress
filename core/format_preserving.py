import re
from typing import Dict, List, Tuple, Optional
import json

class FormatPreserver:
    """Preserve and restore formatting/syntax in compressed streams"""
    
    def __init__(self):
        self.format_markers = {
            'indent': '§I',
            'newline': '§N',
            'space': '§S',
            'tab': '§T',
            'bracket_open': '§{',
            'bracket_close': '§}',
            'paren_open': '§(',
            'paren_close': '§)',
            'quote': '§Q',
            'semicolon': '§;',
            'colon': '§:',
            'comma': '§,'
        }
        
        self.syntax_templates = self._init_syntax_templates()
    
    def _init_syntax_templates(self) -> Dict:
        """Initialize syntax templates for different languages"""
        return {
            'python': {
                'function': '§Ndef §S§VAR§(§ARGS§)§:§N§I§BODY',
                'class': '§Nclass §S§VAR§(§BASE§)§:§N§I§BODY',
                'if': '§Nif §S§COND§:§N§I§BODY',
                'for': '§Nfor §S§VAR §Sin §S§ITER§:§N§I§BODY',
                'import': '§Nimport §S§MODULE',
                'from_import': '§Nfrom §S§MODULE §Simport §S§ITEMS'
            },
            'javascript': {
                'function': '§Nfunction §S§VAR§(§ARGS§) §{§N§I§BODY§N§}',
                'arrow': '§Nconst §S§VAR §S= §S§(§ARGS§) §S=> §S§{§N§I§BODY§N§}',
                'class': '§Nclass §S§VAR §S§{§N§I§BODY§N§}',
                'if': '§Nif §S§(§COND§) §S§{§N§I§BODY§N§}',
                'for': '§Nfor §S§(§INIT§; §COND§; §INCR§) §S§{§N§I§BODY§N§}'
            },
            'generic': {
                'block': '§N§{§N§I§CONTENT§N§}',
                'statement': '§N§CONTENT§;',
                'assignment': '§N§VAR §S= §S§VALUE'
            }
        }
    
    def add_format_markers(self, content: str, language: str = 'python') -> Tuple[str, Dict]:
        """Add format preservation markers to content"""
        marked = content
        format_map = {}
        
        # Preserve indentation
        indent_pattern = r'^([ \t]+)'
        lines = marked.split('\n')
        formatted_lines = []
        
        for i, line in enumerate(lines):
            indent_match = re.match(indent_pattern, line)
            if indent_match:
                indent = indent_match.group(1)
                indent_level = len(indent.replace('\t', '    ')) // 4
                format_key = f"indent_{i}"
                format_map[format_key] = indent
                
                # Replace with marker
                line = re.sub(indent_pattern, f'§I{indent_level}§', line)
            
            formatted_lines.append(line)
        
        marked = '\n'.join(formatted_lines)
        
        # Preserve critical syntax elements
        syntax_preservations = [
            (r'(\s{2,})', '§S§'),  # Multiple spaces
            (r'(\t+)', '§T§'),      # Tabs
            (r'(\n{2,})', '§N§'),   # Multiple newlines
        ]
        
        for pattern, marker in syntax_preservations:
            matches = re.finditer(pattern, marked)
            for match in matches:
                format_map[marker + str(match.start())] = match.group(1)
                marked = marked[:match.start()] + marker + marked[match.end():]
        
        return marked, format_map
    
    def create_syntax_aware_compression(self, code: str, language: str = 'python') -> Dict:
        """Create compression that preserves syntax structure"""
        
        # Detect language if not specified
        if language == 'auto':
            language = self._detect_language(code)
        
        templates = self.syntax_templates.get(language, self.syntax_templates['generic'])
        compressed_blocks = []
        
        # Extract and compress structural elements
        if language == 'python':
            compressed_blocks.extend(self._compress_python_syntax(code, templates))
        elif language == 'javascript':
            compressed_blocks.extend(self._compress_javascript_syntax(code, templates))
        else:
            compressed_blocks.extend(self._compress_generic_syntax(code, templates))
        
        return {
            'compressed': ''.join(compressed_blocks),
            'language': language,
            'template_refs': list(templates.keys())
        }
    
    def _compress_python_syntax(self, code: str, templates: Dict) -> List[str]:
        """Compress Python-specific syntax"""
        compressed = []
        
        # Function definitions
        func_pattern = r'def\s+(\w+)\s*\((.*?)\)\s*:\s*(.*?)(?=\ndef\s|\nclass\s|\Z)'
        functions = re.finditer(func_pattern, code, re.DOTALL)
        
        for match in functions:
            name = match.group(1)
            args = match.group(2)
            body = match.group(3)
            
            # Compress using template
            compressed_func = f"§PF:{name}:{self._compress_args(args)}:{self._compress_body(body)}"
            compressed.append(compressed_func)
        
        # Class definitions
        class_pattern = r'class\s+(\w+)(?:\((.*?)\))?\s*:\s*(.*?)(?=\nclass\s|\ndef\s|\Z)'
        classes = re.finditer(class_pattern, code, re.DOTALL)
        
        for match in classes:
            name = match.group(1)
            base = match.group(2) or ''
            body = match.group(3)
            
            compressed_class = f"§PC:{name}:{base}:{self._compress_body(body)}"
            compressed.append(compressed_class)
        
        return compressed
    
    def _compress_javascript_syntax(self, code: str, templates: Dict) -> List[str]:
        """Compress JavaScript-specific syntax"""
        compressed = []
        
        # Arrow functions
        arrow_pattern = r'(?:const|let|var)\s+(\w+)\s*=\s*\((.*?)\)\s*=>\s*\{(.*?)\}'
        arrows = re.finditer(arrow_pattern, code, re.DOTALL)
        
        for match in arrows:
            name = match.group(1)
            args = match.group(2)
            body = match.group(3)
            
            compressed_arrow = f"§JA:{name}:{self._compress_args(args)}:{self._compress_body(body)}"
            compressed.append(compressed_arrow)
        
        return compressed
    
    def _compress_generic_syntax(self, code: str, templates: Dict) -> List[str]:
        """Compress generic syntax"""
        # Simple line-based compression
        lines = code.split('\n')
        compressed = []
        
        for line in lines:
            if line.strip():
                compressed.append(f"§L:{line.strip()}")
        
        return compressed
    
    def _compress_args(self, args: str) -> str:
        """Compress function arguments"""
        # Remove spaces, keep structure
        args = re.sub(r'\s+', '', args)
        return args[:20] if len(args) > 20 else args
    
    def _compress_body(self, body: str) -> str:
        """Compress function/class body"""
        # Remove comments and excess whitespace
        body = re.sub(r'#.*$', '', body, flags=re.MULTILINE)
        body = re.sub(r'\s+', ' ', body)
        return body[:50] if len(body) > 50 else body
    
    def _detect_language(self, code: str) -> str:
        """Auto-detect programming language"""
        python_indicators = ['def ', 'import ', 'from ', 'class ', 'self.', 'print(']
        js_indicators = ['function ', 'const ', 'let ', 'var ', '=>', 'console.log']
        
        python_score = sum(1 for ind in python_indicators if ind in code)
        js_score = sum(1 for ind in js_indicators if ind in code)
        
        if python_score > js_score:
            return 'python'
        elif js_score > python_score:
            return 'javascript'
        else:
            return 'generic'
    
    def restore_formatting(self, compressed: str, format_map: Dict) -> str:
        """Restore original formatting from compressed stream"""
        restored = compressed
        
        # Replace format markers
        for marker, original in self.format_markers.items():
            pattern = re.escape(original)
            restored = re.sub(pattern, format_map.get(marker, ' '), restored)
        
        # Restore indentation
        indent_pattern = r'§I(\d+)§'
        indent_matches = re.finditer(indent_pattern, restored)
        
        for match in indent_matches:
            level = int(match.group(1))
            indent = '    ' * level
            restored = restored.replace(match.group(0), indent)
        
        # Restore template structures
        template_pattern = r'§P[FC]:([^:]+):([^:]+):(.+?)(?=§|$)'
        template_matches = re.finditer(template_pattern, restored)
        
        for match in template_matches:
            template_type = match.group(0)[:3]
            name = match.group(1)
            args = match.group(2)
            body = match.group(3)
            
            if template_type == '§PF':  # Python function
                restored_func = f"def {name}({args}):\n    {body}"
                restored = restored.replace(match.group(0), restored_func)
            elif template_type == '§PC':  # Python class
                base = f"({args})" if args else ""
                restored_class = f"class {name}{base}:\n    {body}"
                restored = restored.replace(match.group(0), restored_class)
        
        return restored
    
    def create_llm_friendly_format(self, compressed: str) -> str:
        """Create format that LLMs can easily emit with proper syntax"""
        
        # Add clear delimiters
        formatted = f"<<<COMPRESSED_START>>>\n{compressed}\n<<<COMPRESSED_END>>>"
        
        # Add syntax hints
        hints = []
        
        # Detect compression patterns
        if '§PF:' in compressed:
            hints.append("Contains Python functions")
        if '§PC:' in compressed:
            hints.append("Contains Python classes")
        if '§JA:' in compressed:
            hints.append("Contains JavaScript arrow functions")
        
        if hints:
            formatted = f"<<<SYNTAX_HINTS: {', '.join(hints)}>>>\n{formatted}"
        
        return formatted
    
    def validate_compressed_syntax(self, compressed: str) -> Tuple[bool, List[str]]:
        """Validate that compressed format maintains syntax integrity"""
        errors = []
        
        # Check for balanced markers
        for marker, symbol in self.format_markers.items():
            if symbol in ['§{', '§(']:  # Opening brackets
                closing = symbol.replace('{', '}').replace('(', ')')
                open_count = compressed.count(symbol)
                close_count = compressed.count(closing)
                if open_count != close_count:
                    errors.append(f"Unbalanced {marker}: {open_count} open, {close_count} close")
        
        # Check for valid template structures
        template_pattern = r'§[PJ][CFA]:'
        templates = re.findall(template_pattern, compressed)
        for template in templates:
            if compressed.count(template) != compressed.count(template + ':'):
                errors.append(f"Malformed template: {template}")
        
        # Check indentation markers
        indent_pattern = r'§I(\d+)§'
        indents = re.findall(indent_pattern, compressed)
        for indent in indents:
            if int(indent) > 10:  # Suspicious deep indentation
                errors.append(f"Excessive indentation level: {indent}")
        
        return len(errors) == 0, errors