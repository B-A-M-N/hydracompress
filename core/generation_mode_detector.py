#!/usr/bin/env python3
"""
Generation Mode Detection and Handling
Automatically detect when LLM needs full content for generation vs analysis
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

class QueryMode(Enum):
    """Different modes based on query intent"""
    GENERATION = "generation"      # Needs full content for code generation
    ANALYSIS = "analysis"          # Can work with compressed content
    SEARCH = "search"              # Looking for specific information
    MODIFICATION = "modification"   # Needs targeted decompression
    DOCUMENTATION = "documentation" # Can work with signatures

@dataclass
class ModeDetectionResult:
    """Result of mode detection"""
    mode: QueryMode
    confidence: float
    reasoning: str
    decompression_needed: bool
    decompression_targets: List[str]
    compression_strategy: str

class GenerationModeDetector:
    """
    Detect query intent and adjust compression accordingly
    """
    
    def __init__(self):
        # Keywords indicating different modes
        self.generation_keywords = [
            'write', 'create', 'implement', 'build', 'generate', 'code',
            'function', 'class', 'script', 'program', 'develop', 'make',
            'add', 'new', 'construct', 'design', 'produce'
        ]
        
        self.analysis_keywords = [
            'analyze', 'explain', 'understand', 'what', 'how', 'why',
            'describe', 'review', 'examine', 'inspect', 'check',
            'evaluate', 'assess', 'study', 'investigate'
        ]
        
        self.search_keywords = [
            'find', 'search', 'locate', 'where', 'which', 'get',
            'retrieve', 'lookup', 'discover', 'identify', 'show'
        ]
        
        self.modification_keywords = [
            'fix', 'modify', 'change', 'update', 'refactor', 'edit',
            'correct', 'improve', 'optimize', 'enhance', 'adjust',
            'rename', 'move', 'delete', 'remove'
        ]
        
        self.documentation_keywords = [
            'document', 'comment', 'docstring', 'readme', 'usage',
            'example', 'guide', 'help', 'instructions', 'manual'
        ]
        
        # Patterns for more complex detection
        self.generation_patterns = [
            r'(write|create|implement).*(function|class|method|script)',
            r'(build|generate).*(system|component|module)',
            r'(add|new).*(feature|functionality|capability)',
            r'(develop|make).*(application|tool|utility)'
        ]
        
        self.analysis_patterns = [
            r'(what|how|why).*(work|function|operate)',
            r'(explain|describe).*(code|implementation|logic)',
            r'(analyze|review).*(performance|structure|design)'
        ]
        
    def detect_mode(self, query: str) -> ModeDetectionResult:
        """
        Detect the mode based on query intent
        """
        query_lower = query.lower()
        
        # Count keyword matches
        scores = {
            QueryMode.GENERATION: self.score_generation(query_lower),
            QueryMode.ANALYSIS: self.score_analysis(query_lower),
            QueryMode.SEARCH: self.score_search(query_lower),
            QueryMode.MODIFICATION: self.score_modification(query_lower),
            QueryMode.DOCUMENTATION: self.score_documentation(query_lower)
        }
        
        # Get highest scoring mode
        detected_mode = max(scores, key=scores.get)
        confidence = scores[detected_mode]
        
        # Determine decompression needs
        decompression_needed = self.needs_decompression(detected_mode)
        decompression_targets = self.get_decompression_targets(query_lower, detected_mode)
        compression_strategy = self.get_compression_strategy(detected_mode)
        
        # Build reasoning
        reasoning = self.build_reasoning(query, detected_mode, scores)
        
        return ModeDetectionResult(
            mode=detected_mode,
            confidence=confidence,
            reasoning=reasoning,
            decompression_needed=decompression_needed,
            decompression_targets=decompression_targets,
            compression_strategy=compression_strategy
        )
    
    def score_generation(self, query: str) -> float:
        """Score query for generation intent"""
        score = 0.0
        
        # Check keywords
        for keyword in self.generation_keywords:
            if keyword in query:
                score += 0.2
        
        # Check patterns
        for pattern in self.generation_patterns:
            if re.search(pattern, query):
                score += 0.3
        
        # Specific generation indicators
        if 'implement' in query and any(x in query for x in ['function', 'class', 'method']):
            score += 0.5
        if 'create' in query and 'new' in query:
            score += 0.3
        if 'write' in query and 'code' in query:
            score += 0.4
        
        return min(score, 1.0)
    
    def score_analysis(self, query: str) -> float:
        """Score query for analysis intent"""
        score = 0.0
        
        # Check keywords
        for keyword in self.analysis_keywords:
            if keyword in query:
                score += 0.15
        
        # Check patterns
        for pattern in self.analysis_patterns:
            if re.search(pattern, query):
                score += 0.25
        
        # Question words
        if query.startswith(('what', 'how', 'why', 'when', 'where')):
            score += 0.3
        
        return min(score, 1.0)
    
    def score_search(self, query: str) -> float:
        """Score query for search intent"""
        score = 0.0
        
        # Check keywords
        for keyword in self.search_keywords:
            if keyword in query:
                score += 0.2
        
        # Looking for specific items
        if 'find' in query or 'search' in query or 'locate' in query:
            score += 0.4
        if 'where' in query and '?' in query:
            score += 0.3
        
        return min(score, 1.0)
    
    def score_modification(self, query: str) -> float:
        """Score query for modification intent"""
        score = 0.0
        
        # Check keywords
        for keyword in self.modification_keywords:
            if keyword in query:
                score += 0.2
        
        # Specific modification indicators
        if 'fix' in query and ('bug' in query or 'error' in query or 'issue' in query):
            score += 0.5
        if 'refactor' in query or 'optimize' in query:
            score += 0.4
        if 'change' in query or 'modify' in query or 'update' in query:
            score += 0.3
        
        return min(score, 1.0)
    
    def score_documentation(self, query: str) -> float:
        """Score query for documentation intent"""
        score = 0.0
        
        # Check keywords
        for keyword in self.documentation_keywords:
            if keyword in query:
                score += 0.25
        
        # Specific documentation indicators
        if 'document' in query or 'comment' in query:
            score += 0.4
        if 'example' in query or 'usage' in query:
            score += 0.3
        
        return min(score, 1.0)
    
    def needs_decompression(self, mode: QueryMode) -> bool:
        """Determine if mode needs decompression"""
        if mode == QueryMode.GENERATION:
            return "selective"  # SELECTIVE decompression, not full!
        elif mode == QueryMode.MODIFICATION:
            return "targeted"   # Only targeted decompression
        elif mode == QueryMode.ANALYSIS:
            return False  # Can work with compressed
        elif mode == QueryMode.SEARCH:
            return False  # Can search compressed
        elif mode == QueryMode.DOCUMENTATION:
            return False  # Can work with signatures
        return False
    
    def get_decompression_targets(self, query: str, mode: QueryMode) -> List[str]:
        """Get specific targets for decompression"""
        targets = []
        
        if mode == QueryMode.GENERATION:
            # Look for specific file/module mentions
            file_pattern = r'(\w+\.py|\w+\.js|\w+\.java|\w+\.cpp)'
            files = re.findall(file_pattern, query)
            targets.extend(files)
            
            # Look for function/class names
            if 'function' in query:
                func_pattern = r'function\s+(\w+)|def\s+(\w+)'
                funcs = re.findall(func_pattern, query)
                targets.extend([f for tuple in funcs for f in tuple if f])
            
            if 'class' in query:
                class_pattern = r'class\s+(\w+)'
                classes = re.findall(class_pattern, query)
                targets.extend(classes)
        
        elif mode == QueryMode.MODIFICATION:
            # Look for specific items to modify
            if 'fix' in query:
                # Look for error messages or function names
                error_pattern = r'error\s+in\s+(\w+)|fix\s+(\w+)'
                errors = re.findall(error_pattern, query)
                targets.extend([e for tuple in errors for e in tuple if e])
        
        return targets if targets else ['all']  # Default to all if no specific targets
    
    def get_compression_strategy(self, mode: QueryMode) -> str:
        """Get optimal compression strategy for mode"""
        strategies = {
            QueryMode.GENERATION: "selective",      # Selective compression with smart decompression
            QueryMode.ANALYSIS: "moderate",         # Moderate compression
            QueryMode.SEARCH: "aggressive",         # Aggressive compression OK
            QueryMode.MODIFICATION: "targeted",     # Decompress only targets
            QueryMode.DOCUMENTATION: "signatures"   # Keep signatures only
        }
        return strategies.get(mode, "adaptive")
    
    def build_reasoning(self, query: str, mode: QueryMode, scores: Dict) -> str:
        """Build explanation for mode detection"""
        reasoning = f"Detected {mode.value} mode based on:\n"
        
        # Show top scoring indicators
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        for mode_type, score in sorted_scores[:3]:
            if score > 0:
                reasoning += f"  - {mode_type.value}: {score:.1%} confidence\n"
        
        # Add specific indicators found
        if mode == QueryMode.GENERATION:
            if 'implement' in query.lower():
                reasoning += "  - Found 'implement' keyword indicating code generation\n"
            if 'create' in query.lower():
                reasoning += "  - Found 'create' keyword indicating new content\n"
        elif mode == QueryMode.ANALYSIS:
            if query.lower().startswith(('what', 'how', 'why')):
                reasoning += "  - Question format indicates analysis/explanation\n"
        elif mode == QueryMode.MODIFICATION:
            if 'fix' in query.lower():
                reasoning += "  - Found 'fix' keyword indicating modification\n"
        
        return reasoning
    
    def adjust_compression_for_mode(self, content: str, mode_result: ModeDetectionResult) -> Dict:
        """
        Adjust compression based on detected mode
        """
        print(f"\n🎯 MODE-AWARE COMPRESSION")
        print("=" * 60)
        print(f"Detected mode: {mode_result.mode.value}")
        print(f"Confidence: {mode_result.confidence:.1%}")
        print(f"Strategy: {mode_result.compression_strategy}")
        
        if mode_result.decompression_needed:
            print(f"⚠️ Selective decompression for: {mode_result.decompression_targets}")
            
            if mode_result.mode == QueryMode.GENERATION:
                # SELECTIVE compression for generation - NOT full decompression!
                return self.selective_generation_compression(content)
            
            elif mode_result.mode == QueryMode.MODIFICATION:
                # Targeted decompression
                return self.targeted_decompression(content, mode_result.decompression_targets)
        
        else:
            print(f"✅ Compressed content OK for {mode_result.mode.value}")
            
            if mode_result.mode == QueryMode.ANALYSIS:
                # Moderate compression
                return self.moderate_compression(content)
            
            elif mode_result.mode == QueryMode.SEARCH:
                # Aggressive compression  
                return self.aggressive_compression(content)
            
            elif mode_result.mode == QueryMode.DOCUMENTATION:
                # Signature-only compression
                return self.signature_compression(content)
        
        # Default adaptive
        return {
            'content': content,
            'compressed': True,
            'ratio': 2.0,
            'reason': 'Adaptive compression'
        }
    
    def targeted_decompression(self, content: str, targets: List[str]) -> Dict:
        """Decompress only specific targets"""
        # In real implementation, would selectively decompress
        # For now, simplified
        return {
            'content': content,
            'compressed': False,
            'ratio': 1.0,
            'reason': f'Targeted decompression for: {targets}'
        }
    
    def moderate_compression(self, content: str) -> Dict:
        """Apply moderate compression for analysis"""
        # Remove comments and extra whitespace
        compressed = re.sub(r'#.*$', '', content, flags=re.MULTILINE)
        compressed = re.sub(r'\s+', ' ', compressed)
        
        ratio = len(content) / len(compressed) if compressed else 1.0
        
        return {
            'content': compressed,
            'compressed': True,
            'ratio': ratio,
            'reason': 'Moderate compression for analysis'
        }
    
    def aggressive_compression(self, content: str) -> Dict:
        """Apply aggressive compression for search"""
        # Keep only signatures and key structures
        lines = []
        for line in content.split('\n'):
            if any(kw in line for kw in ['def ', 'class ', 'import ']):
                lines.append(line.strip())
        
        compressed = '\n'.join(lines) if lines else content[:100]
        ratio = len(content) / len(compressed) if compressed else 1.0
        
        return {
            'content': compressed,
            'compressed': True,
            'ratio': ratio,
            'reason': 'Aggressive compression for search'
        }
    
    def signature_compression(self, content: str) -> Dict:
        """Keep only signatures for documentation"""
        # Extract signatures
        signatures = []
        signatures.extend(re.findall(r'^def\s+\w+\([^)]*\)', content, re.MULTILINE))
        signatures.extend(re.findall(r'^class\s+\w+[^:]*:', content, re.MULTILINE))
        
        compressed = '\n'.join(signatures) if signatures else content[:100]
        ratio = len(content) / len(compressed) if compressed else 1.0
        
        return {
            'content': compressed,
            'compressed': True,
            'ratio': ratio,
            'reason': 'Signature-only for documentation'
        }
    
    def selective_generation_compression(self, content: str) -> Dict:
        """Selective compression for generation - keep critical parts, compress boilerplate"""
        lines = content.split('\n')
        result_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            
            # Keep critical lines at full fidelity
            if any(keyword in line_stripped for keyword in [
                'def ', 'class ', 'import ', 'from ', 'return ', 'yield',
                'if __name__', 'async def', '@', 'raise ', 'except', 'try:'
            ]):
                result_lines.append(line)
            
            # Keep lines with actual logic
            elif any(op in line_stripped for op in ['=', '==', '!=', '<=', '>=', '<', '>']):
                result_lines.append(line)
            
            # Compress boilerplate and comments
            elif line_stripped.startswith('#'):
                if len(line_stripped) > 50:
                    result_lines.append(line[:50] + "...")
                else:
                    result_lines.append(line)
            
            # Keep docstrings but compress long ones
            elif '"""' in line_stripped or "'''" in line_stripped:
                if len(line_stripped) > 80:
                    result_lines.append(line[:80] + '..."""')
                else:
                    result_lines.append(line)
            
            # Compress long repetitive lines
            elif len(line_stripped) > 100:
                result_lines.append(line[:100] + "...")
            
            # Keep short lines as-is
            else:
                result_lines.append(line)
        
        compressed = '\n'.join(result_lines)
        ratio = len(content) / len(compressed) if compressed else 1.0
        
        return {
            'content': compressed,
            'compressed': True,
            'ratio': ratio,
            'reason': 'Selective compression for generation - preserves structure and logic'
        }


# Test the detector
if __name__ == "__main__":
    detector = GenerationModeDetector()
    
    # Test queries
    test_queries = [
        "Write a function to process data and return results",
        "How does the compression algorithm work?",
        "Find all functions that handle file operations",
        "Fix the bug in the data processing function",
        "Document the main API endpoints with examples",
        "Create a new class for handling user authentication",
        "What is the purpose of the deduplication system?",
        "Refactor the code to improve performance"
    ]
    
    print("GENERATION MODE DETECTION TESTS")
    print("=" * 60)
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = detector.detect_mode(query)
        
        print(f"  Mode: {result.mode.value}")
        print(f"  Confidence: {result.confidence:.1%}")
        print(f"  Decompression: {result.decompression_needed}")
        print(f"  Strategy: {result.compression_strategy}")
        
        # Test compression adjustment
        test_content = """
def process_data(data):
    # Process the data
    result = []
    for item in data:
        result.append(item * 2)
    return result
"""
        
        adjusted = detector.adjust_compression_for_mode(test_content, result)
        print(f"  Compression ratio: {adjusted['ratio']:.1f}x")
        print(f"  Reason: {adjusted['reason']}")