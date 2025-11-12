"""
Intelligent Context-Aware Workflow for HydraCompress
Automatically determines intent and executes appropriate actions
"""

import re
import os
import json
import time
import subprocess
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import ollama

from core.enhanced_dynamic_system import EnhancedDynamicSystem
from core.predictive_context import PredictiveContextLoader
from core.cross_document_patterns import CrossDocumentPatternMiner
from storage.hierarchical_memory import HierarchicalMemorySystem

class Intent(Enum):
    """Detected user intent"""
    GENERATE_CODE = "generate"
    DEBUG_CODE = "debug"
    EXPLAIN_CODE = "explain"
    REFACTOR_CODE = "refactor"
    FIX_ERROR = "fix"
    OPTIMIZE_CODE = "optimize"
    ADD_FEATURE = "add_feature"
    WRITE_TESTS = "tests"
    DOCUMENT_CODE = "document"
    ANSWER_QUESTION = "answer"
    ANALYZE_CODE = "analyze"
    REVIEW_CODE = "review"

@dataclass
class WorkflowContext:
    """Context for workflow execution"""
    prompt: str
    intent: Intent
    code_context: Optional[str] = None
    file_paths: List[str] = None
    error_message: Optional[str] = None
    relevant_files: List[str] = None
    compressed_context: Optional[str] = None
    confidence: float = 0.0

class IntelligentWorkflow:
    """
    Intelligent workflow that automatically determines what to do
    based on user prompt - no mode selection needed
    """
    
    def __init__(self, ollama_host: str = "http://localhost:11434"):
        # Ollama for generation
        self.ollama_host = ollama_host
        self.generation_model = "qwen2.5-coder:1.5b"
        self.embedding_model = "mxbai-embed-large"
        
        try:
            self.client = ollama.Client(host=ollama_host)
            self._test_ollama()
        except:
            self.client = None
            print("⚠️ Ollama not available - some features limited")
        
        # Compression and retrieval
        self.compressor = EnhancedDynamicSystem()
        self.predictor = PredictiveContextLoader()
        self.pattern_miner = CrossDocumentPatternMiner()
        self.memory = HierarchicalMemorySystem()
        
        # Intent patterns
        self.intent_patterns = {
            Intent.GENERATE_CODE: [
                r"(?:write|create|generate|implement|build|code|make)\s+(?:a|an|the|some)?\s*(?:function|class|method|program|script|code)",
                r"(?:can you|could you|please)?\s*(?:write|create|code|implement)",
                r"(?:i need|i want|give me|show me)\s+(?:a|an|code|implementation)",
            ],
            Intent.DEBUG_CODE: [
                r"(?:debug|fix|solve|troubleshoot|find)\s+(?:the|this)?\s*(?:error|bug|issue|problem)",
                r"(?:why|what).+(?:wrong|broken|failing|error)",
                r"(?:not working|doesn't work|fails|crashes|broken)",
                r"(?:error|exception|traceback|stack trace)",
            ],
            Intent.EXPLAIN_CODE: [
                r"(?:explain|describe|what does|how does|understand|clarify)",
                r"(?:what is|what's|tell me about|help me understand)",
                r"(?:how|why|when|where)\s+(?:does|is|should)",
            ],
            Intent.REFACTOR_CODE: [
                r"(?:refactor|improve|clean|optimize|restructure|reorganize)",
                r"(?:make|can you make).+(?:better|cleaner|more efficient|readable)",
                r"(?:simplify|modernize|update|upgrade)",
            ],
            Intent.FIX_ERROR: [
                r"(?:fix|resolve|solve|correct)\s+(?:this|the)?\s*(?:error|exception|issue)",
                r"(?:getting|seeing|have)\s+(?:an|this)?\s*error",
                r"(?:TypeError|ValueError|AttributeError|ImportError|SyntaxError)",
            ],
            Intent.OPTIMIZE_CODE: [
                r"(?:optimize|speed up|make faster|improve performance|accelerate)",
                r"(?:slow|performance|efficient|optimization)",
                r"(?:reduce|minimize|decrease)\s+(?:time|memory|complexity)",
            ],
            Intent.ADD_FEATURE: [
                r"(?:add|implement|include|integrate)\s+(?:a|an|the|this)?\s*(?:feature|functionality|capability)",
                r"(?:extend|enhance|augment|expand)",
                r"(?:can you add|please add|i want to add)",
            ],
            Intent.WRITE_TESTS: [
                r"(?:write|create|generate|add)\s+(?:test|tests|unit test|test case)",
                r"(?:test|testing|coverage|pytest|unittest)",
                r"(?:verify|validate|check|ensure)",
            ],
            Intent.DOCUMENT_CODE: [
                r"(?:document|add comments|comment|annotate)",
                r"(?:documentation|docstring|readme|docs)",
                r"(?:describe|explain)\s+(?:the|this)?\s*(?:code|function|class)",
            ],
            Intent.ANALYZE_CODE: [
                r"(?:analyze|review|audit|inspect|examine)",
                r"(?:code review|analysis|quality|metrics)",
                r"(?:find|identify|detect)\s+(?:issues|problems|improvements)",
            ],
        }
        
        # Context extraction patterns
        self.context_patterns = {
            'file_path': r'(?:file|path|in)\s*[:\s]\s*([^\s]+\.[a-z]+)',
            'error_line': r'(?:line|at)\s+(\d+)',
            'function_name': r'(?:function|method|def)\s+(\w+)',
            'class_name': r'(?:class)\s+(\w+)',
            'error_type': r'(TypeError|ValueError|AttributeError|ImportError|SyntaxError|NameError|KeyError)',
        }
    
    def _test_ollama(self):
        """Test Ollama connection"""
        import requests
        try:
            resp = requests.get(f"{self.ollama_host}/api/tags", timeout=2)
            if resp.status_code == 200:
                print("✅ Ollama connected")
                return True
            else:
                print("⚠️ Ollama not available")
                return False
        except:
            print("⚠️ Ollama not available")
            return False
    
    async def process(self, prompt: str, workspace_files: Dict[str, str] = None) -> str:
        """
        Main entry point - processes any prompt intelligently
        
        Args:
            prompt: User's natural language prompt
            workspace_files: Optional dict of {filename: content} for context
        
        Returns:
            Generated response with code, explanations, fixes, etc.
        """
        # 1. Detect intent
        context = self._analyze_prompt(prompt)
        
        # 2. Gather relevant context
        context = await self._gather_context(context, workspace_files)
        
        # 3. Compress context for maximum information
        context = self._compress_context(context)
        
        # 4. Execute appropriate workflow
        response = await self._execute_workflow(context)
        
        # 5. Record for learning
        self._record_interaction(context, response)
        
        return response
    
    def _analyze_prompt(self, prompt: str) -> WorkflowContext:
        """Analyze prompt to detect intent and extract context"""
        prompt_lower = prompt.lower()
        
        # Detect primary intent
        intent_scores = {}
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, prompt_lower):
                    score += 1
            intent_scores[intent] = score
        
        # Get highest scoring intent
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            confidence = intent_scores[best_intent] / max(1, len(self.intent_patterns[best_intent]))
        else:
            best_intent = Intent.ANSWER_QUESTION
            confidence = 0.5
        
        # Extract context elements
        context = WorkflowContext(
            prompt=prompt,
            intent=best_intent,
            confidence=confidence,
            file_paths=[]
        )
        
        # Extract file paths
        file_matches = re.findall(self.context_patterns['file_path'], prompt)
        if file_matches:
            context.file_paths = file_matches
        
        # Extract error information
        error_type_match = re.search(self.context_patterns['error_type'], prompt)
        if error_type_match:
            context.error_message = error_type_match.group(0)
        
        # Extract code if provided in backticks
        code_blocks = re.findall(r'```[\s\S]*?```', prompt)
        if code_blocks:
            context.code_context = '\n'.join(block.strip('`') for block in code_blocks)
        
        return context
    
    async def _gather_context(self, context: WorkflowContext, 
                             workspace_files: Dict[str, str] = None) -> WorkflowContext:
        """Gather relevant context from workspace and memory"""
        relevant_files = []
        
        # 1. Check mentioned files
        if context.file_paths and workspace_files:
            for path in context.file_paths:
                if path in workspace_files:
                    relevant_files.append(workspace_files[path])
        
        # 2. Predictive context loading
        if context.intent in [Intent.DEBUG_CODE, Intent.FIX_ERROR]:
            # Predict related files for debugging
            predictions = self.predictor.predict_next_contexts(
                context.prompt[:100], 
                context.prompt
            )
            for doc_id, _ in predictions:  # Include ALL predictions, not just 3
                if doc_id in workspace_files:
                    relevant_files.append(workspace_files[doc_id])
        
        # 3. Search for relevant code in workspace
        if workspace_files and context.intent in [Intent.REFACTOR_CODE, Intent.ADD_FEATURE]:
            # Use cross-document patterns to find related code
            analysis = self.pattern_miner.analyze_document_set(workspace_files)
            # Add files with relevant patterns
            for pattern_id, pattern_info in analysis['cross_document_patterns'].items():
                for doc in pattern_info['documents']:  # Include ALL documents with patterns
                    if doc in workspace_files:
                        relevant_files.append(workspace_files[doc])
        
        # 4. Retrieve from memory based on intent
        memory_context = await self._retrieve_from_memory(context)
        if memory_context:
            relevant_files.extend(memory_context)
        
        context.relevant_files = relevant_files
        return context
    
    def _compress_context(self, context: WorkflowContext) -> WorkflowContext:
        """Compress gathered context for maximum information in prompt"""
        if not context.relevant_files:
            return context
        
        # Combine all context
        combined_context = '\n'.join(context.relevant_files)
        
        # Compress using dynamic system
        result = self.compressor.analyze_and_compress(combined_context)
        
        # Store compressed context
        context.compressed_context = result['compressed']
        
        # Get stats safely
        original_size = result.get('analysis', {}).get('chars', len(combined_context))
        compressed_size = len(result['compressed'])
        ratio = result.get('ratio', original_size / compressed_size if compressed_size > 0 else 1.0)
        
        print(f"📊 Context compressed: {original_size:,} → {compressed_size:,} chars ({ratio:.1f}x)")
        
        return context
    
    async def _execute_workflow(self, context: WorkflowContext) -> str:
        """Execute the appropriate workflow based on intent"""
        
        # Build prompt based on intent
        if context.intent == Intent.GENERATE_CODE:
            return await self._generate_code(context)
        elif context.intent == Intent.DEBUG_CODE:
            return await self._debug_code(context)
        elif context.intent == Intent.EXPLAIN_CODE:
            return await self._explain_code(context)
        elif context.intent == Intent.REFACTOR_CODE:
            return await self._refactor_code(context)
        elif context.intent == Intent.FIX_ERROR:
            return await self._fix_error(context)
        elif context.intent == Intent.OPTIMIZE_CODE:
            return await self._optimize_code(context)
        elif context.intent == Intent.ADD_FEATURE:
            return await self._add_feature(context)
        elif context.intent == Intent.WRITE_TESTS:
            return await self._write_tests(context)
        elif context.intent == Intent.DOCUMENT_CODE:
            return await self._document_code(context)
        elif context.intent == Intent.ANALYZE_CODE:
            return await self._analyze_code(context)
        else:
            return await self._answer_question(context)
    
    async def _generate_code(self, context: WorkflowContext) -> str:
        """Generate code based on requirements"""
        prompt = f"""Generate code for the following request:

Request: {context.prompt}

{self._format_context(context)}

Provide a complete, working implementation with best practices.
"""
        return await self._call_ollama(prompt)
    
    async def _debug_code(self, context: WorkflowContext) -> str:
        """Debug code and identify issues"""
        prompt = f"""Debug the following code issue:

Problem: {context.prompt}

{self._format_context(context)}

1. Identify the root cause
2. Explain why it's happening
3. Provide the fix
4. Show the corrected code
"""
        return await self._call_ollama(prompt)
    
    async def _explain_code(self, context: WorkflowContext) -> str:
        """Explain code functionality"""
        prompt = f"""Explain the following code:

Question: {context.prompt}

{self._format_context(context)}

Provide a clear explanation of:
1. What the code does
2. How it works
3. Key concepts used
4. Any potential issues or improvements
"""
        return await self._call_ollama(prompt)
    
    async def _refactor_code(self, context: WorkflowContext) -> str:
        """Refactor code for improvement"""
        prompt = f"""Refactor the following code:

Request: {context.prompt}

{self._format_context(context)}

Improve the code by:
1. Following best practices
2. Improving readability
3. Optimizing performance
4. Reducing complexity

Show the refactored code with explanations of changes.
"""
        return await self._call_ollama(prompt)
    
    async def _fix_error(self, context: WorkflowContext) -> str:
        """Fix specific error"""
        prompt = f"""Fix the following error:

Error: {context.error_message or context.prompt}

{self._format_context(context)}

1. Identify the error cause
2. Provide the corrected code
3. Explain the fix
4. Suggest how to prevent similar errors
"""
        return await self._call_ollama(prompt)
    
    async def _optimize_code(self, context: WorkflowContext) -> str:
        """Optimize code performance"""
        prompt = f"""Optimize the following code:

Request: {context.prompt}

{self._format_context(context)}

Optimize for:
1. Time complexity
2. Space complexity
3. Readability
4. Maintainability

Provide optimized code with performance analysis.
"""
        return await self._call_ollama(prompt)
    
    async def _add_feature(self, context: WorkflowContext) -> str:
        """Add new feature to existing code"""
        prompt = f"""Add the following feature:

Feature Request: {context.prompt}

{self._format_context(context)}

1. Implement the new feature
2. Integrate with existing code
3. Maintain backwards compatibility
4. Include error handling

Show complete implementation with integration points.
"""
        return await self._call_ollama(prompt)
    
    async def _write_tests(self, context: WorkflowContext) -> str:
        """Write tests for code"""
        prompt = f"""Write tests for the following:

Request: {context.prompt}

{self._format_context(context)}

Create comprehensive tests including:
1. Unit tests for individual functions
2. Edge cases
3. Error conditions
4. Integration tests if applicable

Use appropriate testing framework (pytest, unittest, etc).
"""
        return await self._call_ollama(prompt)
    
    async def _document_code(self, context: WorkflowContext) -> str:
        """Add documentation to code"""
        prompt = f"""Document the following code:

Request: {context.prompt}

{self._format_context(context)}

Add:
1. Docstrings for functions/classes
2. Inline comments for complex logic
3. Type hints
4. Usage examples

Follow documentation best practices.
"""
        return await self._call_ollama(prompt)
    
    async def _analyze_code(self, context: WorkflowContext) -> str:
        """Analyze code quality"""
        prompt = f"""Analyze the following code:

Request: {context.prompt}

{self._format_context(context)}

Provide analysis of:
1. Code quality issues
2. Potential bugs
3. Performance concerns
4. Security vulnerabilities
5. Suggested improvements

Be specific and actionable.
"""
        return await self._call_ollama(prompt)
    
    async def _answer_question(self, context: WorkflowContext) -> str:
        """Answer general programming questions"""
        prompt = f"""Answer the following question:

Question: {context.prompt}

{self._format_context(context)}

Provide a clear, helpful answer with examples if applicable.
"""
        return await self._call_ollama(prompt)
    
    def _format_context(self, context: WorkflowContext) -> str:
        """Format context for prompt"""
        parts = []
        
        if context.code_context:
            parts.append(f"Code:\n```\n{context.code_context}\n```")
        
        if context.compressed_context:
            parts.append(f"Context (compressed):\n{context.compressed_context[:2000]}")
        
        if context.error_message:
            parts.append(f"Error: {context.error_message}")
        
        return '\n\n'.join(parts)
    
    async def _call_ollama(self, prompt: str, max_tokens: int = 2000) -> str:
        """Call Ollama for generation"""
        if not self.client:
            return "⚠️ Ollama not available. Please ensure Ollama is running with qwen2.5-coder:1.5b model."
        
        try:
            response = self.client.generate(
                model=self.generation_model,
                prompt=prompt,
                options={
                    "num_predict": max_tokens,
                    "temperature": 0.7,
                    "top_p": 0.9,
                }
            )
            
            return response['response']
        
        except Exception as e:
            return f"❌ Generation failed: {e}\n\nPrompt was:\n{prompt[:500]}..."
    
    async def _retrieve_from_memory(self, context: WorkflowContext) -> List[str]:
        """Retrieve relevant context from memory"""
        # Try to retrieve from memory tiers
        retrieved = []
        
        try:
            # Check if we have recent similar queries
            query_key = f"query:{context.prompt[:50]}"
            
            # Try L1 (RAM cache)
            if hasattr(self.memory, 'l1_ram'):
                recent = self.memory.l1_ram.get(query_key)
                if recent:
                    retrieved.append(recent)
            
            # Try L2 (Redis if available)
            if hasattr(self.memory, 'l2_cache') and self.memory.l2_cache:
                try:
                    cached = self.memory.l2_cache.get(query_key)
                    if cached:
                        retrieved.append(cached.decode('utf-8'))
                except:
                    pass
        except Exception:
            # Memory retrieval is optional, don't fail
            pass
        
        return retrieved
    
    def _record_interaction(self, context: WorkflowContext, response: str):
        """Record interaction for learning"""
        # Record in predictive context
        doc_id = f"interaction_{int(time.time())}"
        self.predictor.record_access(doc_id, context.prompt)
        
        # Store in memory for future retrieval
        try:
            self.memory.store_context(response, "L1", doc_id)
        except:
            # Storage is optional
            pass
        
        # Update pattern library if code was generated
        if context.intent in [Intent.GENERATE_CODE, Intent.REFACTOR_CODE]:
            # Extract any patterns from generated code
            code_blocks = re.findall(r'```[\s\S]*?```', response)
            if code_blocks:
                for block in code_blocks:
                    self.pattern_miner.analyze_document_set({doc_id: block})
    
    def analyze_intent_confidence(self, prompt: str) -> Dict:
        """Analyze intent detection confidence"""
        context = self._analyze_prompt(prompt)
        
        return {
            'detected_intent': context.intent.value,
            'confidence': context.confidence,
            'extracted_context': {
                'has_code': context.code_context is not None,
                'file_paths': context.file_paths,
                'error_detected': context.error_message is not None
            }
        }


class StreamingWorkflow(IntelligentWorkflow):
    """
    Streaming version for real-time response
    """
    
    async def process_streaming(self, prompt: str, workspace_files: Dict[str, str] = None):
        """Process with streaming response"""
        # Detect intent and gather context
        context = self._analyze_prompt(prompt)
        context = await self._gather_context(context, workspace_files)
        context = self._compress_context(context)
        
        # Build appropriate prompt
        if context.intent == Intent.GENERATE_CODE:
            full_prompt = f"""Generate code for: {context.prompt}
{self._format_context(context)}
Provide complete implementation."""
        else:
            full_prompt = f"""{context.prompt}
{self._format_context(context)}"""
        
        # Stream response
        if self.client:
            try:
                stream = self.client.generate(
                    model=self.generation_model,
                    prompt=full_prompt,
                    stream=True,
                    options={"num_predict": 2000}
                )
                
                for chunk in stream:
                    yield chunk['response']
                    
            except Exception as e:
                yield f"❌ Error: {e}"
        else:
            yield "⚠️ Ollama not available"