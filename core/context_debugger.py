import re
"""
Context Debugger for HydraCompress
Identifies and fixes context management failures
"""

import json
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

class ContextFailureMode(Enum):
    """Types of context failures"""
    NO_HISTORY = "no_conversation_history"
    OVER_COMPRESSION = "context_destroyed_by_compression"
    MISSING_DICTIONARY = "pattern_dictionary_unavailable"
    WRONG_RETRIEVAL = "rag_returning_wrong_context"
    INSTRUCTION_LOSS = "instructions_compressed_away"
    MODEL_CONFUSION = "model_cannot_understand_compressed"
    STATE_LOSS = "conversation_state_not_maintained"

@dataclass
class ContextDiagnostic:
    """Diagnostic information for context issues"""
    failure_mode: ContextFailureMode
    severity: str  # "critical", "high", "medium", "low"
    details: Dict
    suggested_fix: str
    validation_test: str

class ContextDebugger:
    """
    Debug and fix context management issues in HydraCompress
    """
    
    def __init__(self):
        self.diagnostics = []
        self.context_history = []
        self.compression_log = []
        
    def diagnose_context_failure(self, 
                                prompt: str, 
                                response: str,
                                expected_behavior: str) -> List[ContextDiagnostic]:
        """
        Diagnose why context isn't working
        """
        diagnostics = []
        
        # Test 1: Check if conversation history is present
        if not self.check_conversation_history(prompt):
            diagnostics.append(ContextDiagnostic(
                failure_mode=ContextFailureMode.NO_HISTORY,
                severity="critical",
                details={
                    "prompt_length": len(prompt),
                    "has_previous_context": "previous" in prompt.lower(),
                    "has_continue": "continue" in prompt.lower()
                },
                suggested_fix="Ensure conversation history is concatenated before compression",
                validation_test="Check if prompt contains previous turns"
            ))
        
        # Test 2: Check compression ratio
        compression_ratio = self.check_compression_destruction(prompt)
        if compression_ratio > 50:  # Too aggressive
            diagnostics.append(ContextDiagnostic(
                failure_mode=ContextFailureMode.OVER_COMPRESSION,
                severity="high",
                details={
                    "compression_ratio": compression_ratio,
                    "pattern_references": prompt.count("@"),
                    "readable_content": len([w for w in prompt.split() if not w.startswith("@")])
                },
                suggested_fix="Reduce compression aggressiveness for instructions",
                validation_test="Decompress and verify content preservation"
            ))
        
        # Test 3: Check pattern dictionary
        if "@" in prompt and not self.verify_pattern_dictionary(prompt):
            diagnostics.append(ContextDiagnostic(
                failure_mode=ContextFailureMode.MISSING_DICTIONARY,
                severity="critical",
                details={
                    "pattern_references": self.extract_pattern_references(prompt),
                    "dictionary_available": False
                },
                suggested_fix="Include pattern dictionary with compressed content",
                validation_test="Verify all pattern IDs have definitions"
            ))
        
        # Test 4: Check response quality
        if self.is_generic_response(response, expected_behavior):
            diagnostics.append(ContextDiagnostic(
                failure_mode=ContextFailureMode.MODEL_CONFUSION,
                severity="high",
                details={
                    "response_length": len(response),
                    "specificity_score": self.calculate_specificity(response),
                    "expected_keywords": self.extract_expected_keywords(expected_behavior)
                },
                suggested_fix="Provide more explicit context or reduce compression",
                validation_test="Test with uncompressed context"
            ))
        
        return diagnostics
    
    def check_conversation_history(self, prompt: str) -> bool:
        """Check if conversation history is included"""
        indicators = [
            "previous", "earlier", "before", "discussed",
            "mentioned", "said", "conversation", "context"
        ]
        return any(indicator in prompt.lower() for indicator in indicators)
    
    def check_compression_destruction(self, prompt: str) -> float:
        """Calculate how aggressive compression is"""
        # Count compression artifacts
        pattern_count = prompt.count("@")
        hash_count = len([w for w in prompt.split() if len(w) == 6 and w.isalnum()])
        
        # Estimate original size
        if pattern_count > 0:
            estimated_original = pattern_count * 100  # Assume each pattern is ~100 chars
            return estimated_original / len(prompt)
        
        return 1.0
    
    def verify_pattern_dictionary(self, prompt: str) -> bool:
        """Verify pattern dictionary is available"""
        patterns = self.extract_pattern_references(prompt)
        # In real implementation, would check actual dictionary
        return len(patterns) == 0 or hasattr(self, 'pattern_dictionary')
    
    def extract_pattern_references(self, prompt: str) -> List[str]:
        """Extract all pattern references from prompt"""
        import re
        return re.findall(r'@\w+:[a-f0-9]+', prompt)
    
    def is_generic_response(self, response: str, expected: str) -> bool:
        """Check if response is generic/confused"""
        generic_indicators = [
            "I don't have", "I cannot see", "no previous",
            "could you provide", "I need more", "unclear"
        ]
        
        has_generic = any(ind in response.lower() for ind in generic_indicators)
        lacks_specifics = not any(word in response.lower() 
                                  for word in expected.lower().split()[:5])
        
        return has_generic or lacks_specifics
    
    def calculate_specificity(self, text: str) -> float:
        """Calculate how specific/detailed text is"""
        # Simple heuristic: unique words / total words
        words = text.lower().split()
        if not words:
            return 0.0
        return len(set(words)) / len(words)
    
    def extract_expected_keywords(self, expected: str) -> List[str]:
        """Extract keywords that should appear in response"""
        # Simple extraction - would be more sophisticated in practice
        import re
        words = re.findall(r'\b\w{4,}\b', expected.lower())
        return list(set(words))[:10]
    
    def build_debug_prompt(self, original_prompt: str, 
                          conversation_history: List[str]) -> str:
        """
        Build a debug prompt that preserves context
        """
        debug_sections = []
        
        # 1. Explicit context reminder
        debug_sections.append("=== CONVERSATION CONTEXT ===")
        debug_sections.append(f"This is turn {len(conversation_history) + 1} of our conversation.")
        debug_sections.append("Previous discussion summary:")
        
        # 2. Include key points from history
        for i, turn in enumerate(conversation_history[-3:], 1):  # Last 3 turns
            debug_sections.append(f"Turn {i}: {turn[:200]}...")
        
        # 3. Current request with explicit continuity
        debug_sections.append("\n=== CURRENT REQUEST ===")
        debug_sections.append("Continuing from above context:")
        debug_sections.append(original_prompt)
        
        # 4. Explicit instructions to maintain context
        debug_sections.append("\n=== INSTRUCTIONS ===")
        debug_sections.append("- Use the conversation context above")
        debug_sections.append("- Continue from where we left off")
        debug_sections.append("- Reference previous discussion points")
        
        return "\n".join(debug_sections)
    
    def validate_compression_preservation(self, 
                                        original: str, 
                                        compressed: str,
                                        decompressed: str) -> Dict:
        """
        Validate that compression preserves meaning
        """
        validation = {
            "compression_ratio": len(original) / len(compressed) if compressed else 0,
            "decompression_ratio": len(decompressed) / len(original) if original else 0,
            "tests": []
        }
        
        # Test 1: Key instructions preserved
        key_phrases = ["generate", "complete", "continue", "implement", "fix"]
        for phrase in key_phrases:
            if phrase in original.lower():
                preserved = phrase in decompressed.lower()
                validation["tests"].append({
                    "phrase": phrase,
                    "preserved": preserved,
                    "critical": True
                })
        
        # Test 2: Code structure preserved
        if "def " in original or "class " in original:
            structure_preserved = ("def " in decompressed or 
                                  "class " in decompressed or
                                  "@func" in compressed or
                                  "@class" in compressed)
            validation["tests"].append({
                "test": "code_structure",
                "preserved": structure_preserved
            })
        
        # Test 3: Semantic similarity
        original_words = set(original.lower().split())
        decompressed_words = set(decompressed.lower().split())
        similarity = len(original_words & decompressed_words) / len(original_words) if original_words else 0
        
        validation["semantic_similarity"] = similarity
        validation["acceptable"] = similarity > 0.7  # 70% similarity threshold
        
        return validation
    
    def create_diagnostic_report(self, diagnostics: List[ContextDiagnostic]) -> str:
        """
        Create a comprehensive diagnostic report
        """
        report = []
        report.append("=" * 60)
        report.append("HYDRACOMPRESS CONTEXT DIAGNOSTIC REPORT")
        report.append("=" * 60)
        
        if not diagnostics:
            report.append("✅ No context issues detected")
            return "\n".join(report)
        
        # Group by severity
        critical = [d for d in diagnostics if d.severity == "critical"]
        high = [d for d in diagnostics if d.severity == "high"]
        medium = [d for d in diagnostics if d.severity == "medium"]
        
        if critical:
            report.append("\n🔴 CRITICAL ISSUES:")
            for diag in critical:
                report.append(f"\n  Issue: {diag.failure_mode.value}")
                report.append(f"  Details: {json.dumps(diag.details, indent=4)}")
                report.append(f"  Fix: {diag.suggested_fix}")
                report.append(f"  Test: {diag.validation_test}")
        
        if high:
            report.append("\n🟡 HIGH PRIORITY ISSUES:")
            for diag in high:
                report.append(f"\n  Issue: {diag.failure_mode.value}")
                report.append(f"  Fix: {diag.suggested_fix}")
        
        report.append("\n" + "=" * 60)
        report.append("RECOMMENDED ACTIONS:")
        report.append("1. Test without compression first")
        report.append("2. Verify conversation history is included")
        report.append("3. Check pattern dictionary availability")
        report.append("4. Reduce compression ratio for instructions")
        
        return "\n".join(report)
    
    def fix_context_chain(self, 
                         prompt: str,
                         conversation_history: List[str],
                         compression_enabled: bool = True) -> Tuple[str, Dict]:
        """
        Fix the context chain to ensure proper context passing
        """
        fixes_applied = {}
        
        # Fix 1: Ensure conversation history is included
        if conversation_history and not self.check_conversation_history(prompt):
            prompt = self.build_debug_prompt(prompt, conversation_history)
            fixes_applied["added_history"] = True
        
        # Fix 2: Protect critical instructions from compression
        protected_prompt = self.protect_instructions(prompt)
        if protected_prompt != prompt:
            prompt = protected_prompt
            fixes_applied["protected_instructions"] = True
        
        # Fix 3: Add explicit context markers
        if not prompt.startswith("=== CONTEXT"):
            prompt = self.add_context_markers(prompt, conversation_history)
            fixes_applied["added_markers"] = True
        
        # Fix 4: Limit compression ratio
        if compression_enabled:
            # Use moderate compression instead of aggressive
            fixes_applied["compression_level"] = "moderate"
        
        return prompt, fixes_applied
    
    def protect_instructions(self, prompt: str) -> str:
        """
        Protect critical instructions from compression
        """
        protected_phrases = [
            "generate complete",
            "implement all",
            "continue from",
            "fix the",
            "debug this",
            "explain how"
        ]
        
        for phrase in protected_phrases:
            if phrase in prompt.lower():
                # Mark as protected
                prompt = prompt.replace(phrase, f"[[PROTECT:{phrase}]]")
        
        return prompt
    
    def add_context_markers(self, prompt: str, history: List[str]) -> str:
        """
        Add explicit context markers for model
        """
        markers = []
        markers.append(f"=== CONTEXT: Turn {len(history) + 1} ===")
        markers.append(f"=== Previous {len(history)} exchanges ===")
        markers.append(prompt)
        markers.append("=== END CONTEXT ===")
        
        return "\n".join(markers)