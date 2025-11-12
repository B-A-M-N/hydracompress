"""
Context Preservation System for HydraCompress
Ensures critical context is never lost during compression
"""

import re
import json
import hashlib
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from collections import deque

@dataclass
class ContextSegment:
    """Represents a segment of context with metadata"""
    content: str
    importance: float  # 0.0 to 1.0
    segment_type: str  # "instruction", "code", "conversation", "data"
    compressible: bool
    protected: bool
    metadata: Dict

class ContextPreservationSystem:
    """
    Ensures critical context survives compression
    """
    
    def __init__(self, max_context_size: int = 8192):
        self.max_context_size = max_context_size
        self.conversation_buffer = deque(maxlen=10)  # Keep last 10 turns
        self.protected_patterns = self.load_protected_patterns()
        self.importance_weights = {
            "instruction": 1.0,      # Never compress instructions
            "error": 0.9,           # Preserve error context
            "conversation": 0.8,    # Keep conversation flow
            "code": 0.7,           # Code can be moderately compressed
            "example": 0.6,        # Examples can be compressed more
            "data": 0.5,          # Data can be heavily compressed
            "boilerplate": 0.2    # Boilerplate can be aggressively compressed
        }
        
    def load_protected_patterns(self) -> Set[str]:
        """Load patterns that should never be compressed"""
        return {
            # Instructions
            "generate", "complete", "implement", "continue",
            "fix", "debug", "explain", "refactor",
            
            # Context markers
            "previous", "earlier", "discussed", "mentioned",
            "context", "conversation", "above", "below",
            
            # Code generation
            "full code", "complete implementation", "all functions",
            "entire class", "working example", "production ready",
            
            # Quality markers
            "high quality", "best practices", "optimized",
            "efficient", "scalable", "maintainable"
        }
    
    def segment_context(self, full_context: str) -> List[ContextSegment]:
        """
        Segment context into typed, importance-rated segments
        """
        segments = []
        
        # Split by common delimiters
        parts = re.split(r'(```[\s\S]*?```|===.*?===|\n\n)', full_context)
        
        for part in parts:
            if not part.strip():
                continue
            
            segment_type = self.detect_segment_type(part)
            importance = self.calculate_importance(part, segment_type)
            compressible = importance < 0.8
            protected = self.is_protected(part)
            
            segment = ContextSegment(
                content=part,
                importance=importance,
                segment_type=segment_type,
                compressible=compressible and not protected,
                protected=protected,
                metadata={
                    "length": len(part),
                    "has_code": "```" in part or "def " in part,
                    "has_instruction": any(p in part.lower() for p in self.protected_patterns)
                }
            )
            segments.append(segment)
        
        return segments
    
    def detect_segment_type(self, content: str) -> str:
        """Detect the type of content segment"""
        content_lower = content.lower()
        
        # Check for conversation history markers (NEVER compress these)
        if "=== conversation history" in content_lower or \
           "(preserved - not re-compressed)" in content_lower or \
           "=== end conversation history ===" in content_lower:
            return "conversation"  # Will get high importance
        
        # Check for instructions
        instruction_keywords = ["please", "generate", "create", "implement", "fix"]
        if any(kw in content_lower for kw in instruction_keywords):
            return "instruction"
        
        # Check for errors
        if any(err in content_lower for err in ["error", "exception", "failed", "bug"]):
            return "error"
        
        # Check for code
        if "```" in content or "def " in content or "class " in content:
            return "code"
        
        # Check for conversation
        if any(marker in content_lower for marker in ["you said", "i said", "we discussed", "user:", "assistant:"]):
            return "conversation"
        
        # Check for examples
        if "example" in content_lower or "e.g." in content_lower:
            return "example"
        
        # Check for data
        if "{" in content and "}" in content or "[" in content and "]" in content:
            return "data"
        
        # Default
        return "boilerplate"
    
    def calculate_importance(self, content: str, segment_type: str) -> float:
        """Calculate importance score for a segment"""
        base_importance = self.importance_weights.get(segment_type, 0.5)
        
        # Boost importance for protected patterns
        protection_boost = sum(0.1 for pattern in self.protected_patterns 
                              if pattern in content.lower())
        protection_boost = min(protection_boost, 0.3)  # Cap at 0.3
        
        # Boost for recency (if it's recent context)
        recency_boost = 0.0
        if "just" in content.lower() or "now" in content.lower():
            recency_boost = 0.1
        
        # Boost for explicit markers
        marker_boost = 0.0
        if "IMPORTANT" in content or "CRITICAL" in content or "MUST" in content:
            marker_boost = 0.2
        
        total_importance = min(base_importance + protection_boost + recency_boost + marker_boost, 1.0)
        
        return total_importance
    
    def is_protected(self, content: str) -> bool:
        """Check if content should be protected from compression"""
        content_lower = content.lower()
        
        # Check for explicit protection markers
        if "[[PROTECT" in content or "DO NOT COMPRESS" in content:
            return True
        
        # PROTECT ALL CONVERSATION HISTORY
        if "=== conversation history" in content_lower or \
           "(preserved - not re-compressed)" in content_lower or \
           "user:" in content_lower or "assistant:" in content_lower:
            return True
        
        # Check for critical instructions
        critical_phrases = [
            "must include", "must have", "required",
            "do not forget", "remember to", "make sure"
        ]
        
        return any(phrase in content_lower for phrase in critical_phrases)
    
    def preserve_context(self, 
                        full_context: str,
                        target_size: int = None) -> Tuple[str, Dict]:
        """
        Main preservation function - ensures critical context survives
        """
        if target_size is None:
            target_size = self.max_context_size
        
        # Segment the context
        segments = self.segment_context(full_context)
        
        # Sort by importance (descending)
        segments.sort(key=lambda s: s.importance, reverse=True)
        
        # Build preserved context
        preserved_parts = []
        current_size = 0
        compression_map = {}
        
        for segment in segments:
            segment_size = len(segment.content)
            
            if segment.protected or segment.importance >= 0.9:
                # Never compress protected or critical segments
                preserved_parts.append(segment.content)
                current_size += segment_size
                
            elif current_size + segment_size <= target_size:
                # Include if we have space
                if segment.compressible and segment.importance < 0.7:
                    # Compress low-importance segments
                    compressed = self.compress_segment(segment)
                    preserved_parts.append(compressed["content"])
                    compression_map[compressed["id"]] = segment.content
                    current_size += len(compressed["content"])
                else:
                    # Include as-is
                    preserved_parts.append(segment.content)
                    current_size += segment_size
                    
            else:
                # We're at size limit
                if segment.importance > 0.5:
                    # Try to compress and include
                    compressed = self.compress_segment(segment, aggressive=True)
                    if current_size + len(compressed["content"]) <= target_size:
                        preserved_parts.append(compressed["content"])
                        compression_map[compressed["id"]] = segment.content
                        current_size += len(compressed["content"])
                else:
                    # Skip low-importance segments
                    ref_id = f"@skipped:{hashlib.md5(segment.content.encode()).hexdigest()[:6]}"
                    preserved_parts.append(ref_id)
                    compression_map[ref_id] = segment.content
        
        preserved_context = "\n".join(preserved_parts)
        
        return preserved_context, {
            "original_size": len(full_context),
            "preserved_size": len(preserved_context),
            "compression_ratio": len(full_context) / len(preserved_context) if preserved_context else 1.0,
            "segments_total": len(segments),
            "segments_preserved": len([s for s in segments if s.content in preserved_context]),
            "compression_map": compression_map
        }
    
    def compress_segment(self, segment: ContextSegment, aggressive: bool = False) -> Dict:
        """
        Compress a single segment based on its type
        """
        content = segment.content
        segment_hash = hashlib.md5(content.encode()).hexdigest()[:6]
        
        if segment.segment_type == "code":
            # Extract signature only
            if aggressive:
                signatures = re.findall(r'(def \w+\([^)]*\)|class \w+)', content)
                compressed = f"@code:{segment_hash}[{','.join(signatures[:3])}]"
            else:
                # Keep structure
                compressed = self.compress_code_moderate(content, segment_hash)
                
        elif segment.segment_type == "data":
            # Heavy compression for data
            lines = content.count('\n')
            compressed = f"@data:{segment_hash}[{lines}lines]"
            
        elif segment.segment_type == "example":
            # Summarize examples
            first_line = content.split('\n')[0][:50]
            compressed = f"@example:{segment_hash}[{first_line}...]"
            
        elif segment.segment_type == "boilerplate":
            # Maximum compression
            compressed = f"@boilerplate:{segment_hash}"
            
        else:
            # Moderate compression for others
            words = len(content.split())
            compressed = f"@{segment.segment_type}:{segment_hash}[{words}w]"
        
        return {
            "content": compressed,
            "id": segment_hash,
            "original_length": len(content),
            "compressed_length": len(compressed)
        }
    
    def compress_code_moderate(self, code: str, hash_id: str) -> str:
        """Moderate code compression - keep structure"""
        lines = code.split('\n')
        structure = []
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(('def ', 'class ', 'import ', 'from ')):
                structure.append(stripped[:50])
            elif stripped.startswith(('if ', 'for ', 'while ', 'return ')):
                indent = len(line) - len(line.lstrip())
                structure.append(f"{'  ' * (indent // 4)}{stripped.split()[0]}...")
        
        if len(structure) > 10:
            structure = structure[:10] + [f"...+{len(structure)-10} more"]
        
        return f"@code:{hash_id}[\n{chr(10).join(structure)}\n]"
    
    def maintain_conversation_state(self, 
                                   new_turn: str,
                                   response: str = None) -> str:
        """
        Maintain conversation state across turns
        """
        # Add to conversation buffer
        self.conversation_buffer.append({
            "turn": len(self.conversation_buffer) + 1,
            "user": new_turn,
            "assistant": response
        })
        
        # Build conversation context
        context_parts = []
        context_parts.append("=== CONVERSATION HISTORY ===")
        
        for i, turn in enumerate(self.conversation_buffer):
            context_parts.append(f"\nTurn {turn['turn']}:")
            context_parts.append(f"User: {turn['user'][:200]}...")
            if turn['assistant']:
                context_parts.append(f"Assistant: {turn['assistant'][:200]}...")
        
        context_parts.append("\n=== CURRENT TURN ===")
        
        return "\n".join(context_parts)
    
    def create_preservation_report(self, 
                                  original: str,
                                  preserved: str,
                                  compression_map: Dict) -> str:
        """
        Create a report on what was preserved and compressed
        """
        report = []
        report.append("CONTEXT PRESERVATION REPORT")
        report.append("=" * 40)
        report.append(f"Original size: {len(original):,} chars")
        report.append(f"Preserved size: {len(preserved):,} chars")
        report.append(f"Compression ratio: {len(original)/len(preserved):.1f}x")
        report.append("")
        
        # Analyze what was kept
        protected_count = preserved.count("[[PROTECT")
        instruction_count = sum(1 for word in ["generate", "implement", "fix"] 
                              if word in preserved.lower())
        compressed_refs = preserved.count("@")
        
        report.append("Preservation Statistics:")
        report.append(f"  Protected segments: {protected_count}")
        report.append(f"  Instructions preserved: {instruction_count}")
        report.append(f"  Compressed references: {compressed_refs}")
        report.append(f"  Compression map entries: {len(compression_map)}")
        
        # Check critical patterns
        report.append("\nCritical Pattern Check:")
        critical = ["continue", "previous", "context", "complete"]
        for pattern in critical:
            if pattern in original.lower():
                preserved_status = "✅" if pattern in preserved.lower() else "❌"
                report.append(f"  {pattern}: {preserved_status}")
        
        return "\n".join(report)