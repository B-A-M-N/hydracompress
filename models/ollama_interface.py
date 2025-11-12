from typing import Dict, List, Optional, Any, Generator
import json
import time
import logging
import sys
import os

# Fix imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

try:
    import ollama
except ImportError:
    ollama = None

from config.settings import settings

logger = logging.getLogger(__name__)

class OllamaInterface:
    """Interface for Ollama models - embeddings and generation"""
    
    def __init__(self):
        if ollama:
            self.client = ollama.Client(host=settings.OLLAMA_HOST)
        else:
            self.client = None
        self.embedding_model = settings.EMBEDDING_MODEL
        self.generation_model = settings.GENERATION_MODEL
        
        # Check and pull models if needed
        self._ensure_models_available()
    
    def _ensure_models_available(self):
        """Ensure required models are available"""
        try:
            # Check available models
            models = self.client.list()
            available_models = [m.get('name', m.get('model', '')) for m in models.get('models', [])]
            
            # Pull embedding model if not available
            if self.embedding_model not in available_models:
                logger.info(f"Pulling embedding model: {self.embedding_model}")
                self.client.pull(self.embedding_model)
            
            # Pull generation model if not available
            if self.generation_model not in available_models:
                logger.info(f"Pulling generation model: {self.generation_model}")
                self.client.pull(self.generation_model)
                
        except Exception as e:
            logger.error(f"Error ensuring models: {e}")
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text"""
        try:
            response = self.client.embeddings(
                model=self.embedding_model,
                prompt=text
            )
            return response['embedding']
        except Exception as e:
            logger.error(f"Embedding generation error: {e}")
            return None
    
    def batch_embeddings(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            for text in batch:
                embedding = self.generate_embedding(text)
                if embedding:
                    embeddings.append(embedding)
                else:
                    # Use zero vector as fallback
                    embeddings.append([0.0] * 1024)  # Assuming 1024 dim
        
        return embeddings
    
    def generate_code(self, 
                     prompt: str,
                     context: Optional[str] = None,
                     temperature: float = 0.7,
                     max_tokens: int = 8192,  # Increased default
                     stream: bool = False,
                     timeout: int = 60,  # Increased timeout
                     continuation_context: Optional[str] = None) -> Any:
        """Generate code using the generation model with maximum output and continuation support"""
        
        from utils.timeout_handler import TimeoutHandler, GenerationOptimizer
        
        # If continuing, prepend previous context
        if continuation_context:
            prompt = f"{continuation_context}\n\n[CONTINUE FROM HERE]\n\n{prompt}"
        
        # Optimize prompt and context for resource constraints
        prompt = GenerationOptimizer.optimize_prompt(prompt, max_length=4000)
        if context:
            context = GenerationOptimizer.optimize_context(context, max_tokens=8000)
        
        # Build full prompt
        full_prompt = self._build_code_prompt(prompt, context)
        
        try:
            if stream:
                return self._stream_generation(full_prompt, temperature, max_tokens)
            else:
                # Add timeout protection with longer timeout
                @TimeoutHandler.timeout(seconds=timeout, default="# Generation timed out")
                def generate_with_timeout():
                    response = self.client.generate(
                        model=self.generation_model,
                        prompt=full_prompt,
                        options={
                            'temperature': temperature,
                            'num_predict': max_tokens,  # Maximum tokens
                            'stop': [],  # Remove stop sequences for maximum generation
                            'num_thread': 4,  # More threads for faster generation
                            'num_ctx': 32768,  # Maximum context window
                            'repeat_penalty': 1.1,  # Reduce repetition
                            'top_k': 40,
                            'top_p': 0.9
                        }
                    )
                    return response['response']
                
                return generate_with_timeout()
                
        except Exception as e:
            logger.error(f"Code generation error: {e}")
            return "# Generation failed - using fallback\npass"
    
    def generate_with_continuation(self,
                                  prompt: str,
                                  max_continuations: int = 3,
                                  temperature: float = 0.7) -> Dict[str, Any]:
        """Generate with automatic continuation when hitting limits"""
        
        full_response = ""
        continuation_count = 0
        last_chunk = ""
        
        while continuation_count < max_continuations:
            # Generate chunk
            if continuation_count == 0:
                # First generation
                chunk = self.generate_code(
                    prompt=prompt,
                    temperature=temperature,
                    max_tokens=8192,
                    stream=False
                )
            else:
                # Continuation - use last part as context
                continuation_prompt = "Continue generating from where you left off:"
                chunk = self.generate_code(
                    prompt=continuation_prompt,
                    temperature=temperature,
                    max_tokens=8192,
                    stream=False,
                    continuation_context=last_chunk[-500:]  # Last 500 chars as context
                )
            
            if not chunk or chunk == "# Generation failed - using fallback\npass":
                break
            
            full_response += chunk
            last_chunk = chunk
            
            # Check if generation seems complete
            if any(end in chunk[-100:] for end in ['```', 'END', 'DONE', '# Complete']):
                break
            
            # Check if response is getting repetitive
            if len(chunk) > 100:
                last_lines = chunk[-200:].split('\n')
                if len(set(last_lines)) < len(last_lines) / 2:  # Too repetitive
                    break
            
            continuation_count += 1
        
        return {
            'response': full_response,
            'chunks': continuation_count + 1,
            'total_length': len(full_response),
            'complete': continuation_count < max_continuations
        }
    
    def _stream_generation(self, 
                          prompt: str,
                          temperature: float,
                          max_tokens: int) -> Generator:
        """Stream generation response"""
        try:
            stream = self.client.generate(
                model=self.generation_model,
                prompt=prompt,
                stream=True,
                options={
                    'temperature': temperature,
                    'num_predict': max_tokens,
                    'stop': ['```', '<<<END>>>']
                }
            )
            
            for chunk in stream:
                if 'response' in chunk:
                    yield chunk['response']
                    
        except Exception as e:
            logger.error(f"Stream generation error: {e}")
            yield f"Error: {e}"
    
    def _build_code_prompt(self, prompt: str, context: Optional[str]) -> str:
        """Build prompt for code generation"""
        
        if context:
            return f"""You are a code generation assistant working with compressed context.
            
COMPRESSED CONTEXT:
{context}

USER REQUEST:
{prompt}

Please generate the requested code. Format your response as valid code without markdown blocks.

CODE:
"""
        else:
            return f"""You are a code generation assistant.

USER REQUEST:
{prompt}

Please generate the requested code. Format your response as valid code without markdown blocks.

CODE:
"""
    
    def decompress_and_generate(self,
                               compressed_context: str,
                               prompt: str,
                               format_hints: Optional[Dict] = None) -> str:
        """Generate code from compressed context"""
        
        # Build decompression prompt
        decompress_prompt = f"""You are working with compressed code context using these patterns:
        
Pattern References:
- @func:hash - Function template reference
- @class:hash - Class template reference
- @block:type:hash - Code block reference
- @meta:hash - Meta-pattern (pattern of patterns)
- $hex - Short reference for frequently used patterns

Format Markers:
- §I[n]§ - Indentation level n
- §N - Newline
- §S - Space
- §T - Tab

COMPRESSED CONTEXT:
{compressed_context}

{f"FORMAT HINTS: {json.dumps(format_hints)}" if format_hints else ""}

USER REQUEST:
{prompt}

Generate the requested code, expanding any pattern references as needed.

CODE:
"""
        
        try:
            response = self.client.generate(
                model=self.generation_model,
                prompt=decompress_prompt,
                options={
                    'temperature': 0.7,
                    'num_predict': 2000
                }
            )
            return response['response']
            
        except Exception as e:
            logger.error(f"Decompress and generate error: {e}")
            return None
    
    def analyze_code_for_compression(self, code: str) -> Dict:
        """Analyze code to determine best compression strategy"""
        
        prompt = f"""Analyze this code and identify patterns for compression:

CODE:
{code[:2000]}  # Limit for analysis

Identify:
1. Repetitive patterns (functions, classes, blocks)
2. Boilerplate code that can be templated
3. Common import patterns
4. Estimated compression potential (1-10 scale)

Return analysis as JSON:
"""
        
        try:
            response = self.client.generate(
                model=self.generation_model,
                prompt=prompt,
                options={
                    'temperature': 0.3,
                    'num_predict': 500
                }
            )
            
            # Try to parse JSON response
            try:
                analysis = json.loads(response['response'])
            except:
                # Fallback analysis
                analysis = {
                    'patterns_found': True,
                    'compression_potential': 5,
                    'suggested_strategy': 'hierarchical'
                }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Code analysis error: {e}")
            return {
                'patterns_found': False,
                'compression_potential': 1,
                'error': str(e)
            }
    
    def validate_decompression(self, 
                             original: str,
                             decompressed: str) -> Dict:
        """Validate that decompression maintains semantic meaning"""
        
        prompt = f"""Compare these two code snippets for semantic equivalence:

ORIGINAL (first 500 chars):
{original[:500]}

DECOMPRESSED (first 500 chars):
{decompressed[:500]}

Are they semantically equivalent? Return JSON:
{{"equivalent": true/false, "differences": []}}
"""
        
        try:
            response = self.client.generate(
                model=self.generation_model,
                prompt=prompt,
                options={
                    'temperature': 0.1,
                    'num_predict': 200
                }
            )
            
            try:
                result = json.loads(response['response'])
            except:
                result = {
                    'equivalent': False,
                    'differences': ['Could not parse comparison']
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return {
                'equivalent': False,
                'error': str(e)
            }
    
    def get_model_info(self) -> Dict:
        """Get information about available models"""
        try:
            models = self.client.list()
            
            info = {
                'embedding_model': {
                    'name': self.embedding_model,
                    'available': False,
                    'size': None
                },
                'generation_model': {
                    'name': self.generation_model,
                    'available': False,
                    'size': None
                },
                'all_models': []
            }
            
            for model in models.get('models', []):
                model_name = model.get('name', model.get('model', ''))
                model_info = {
                    'name': model_name,
                    'size': model.get('size', 'unknown'),
                    'modified': model.get('modified_at', 'unknown')
                }
                
                info['all_models'].append(model_info)
                
                if model_name == self.embedding_model:
                    info['embedding_model']['available'] = True
                    info['embedding_model']['size'] = model.get('size')
                
                if model_name == self.generation_model:
                    info['generation_model']['available'] = True
                    info['generation_model']['size'] = model.get('size')
            
            return info
            
        except Exception as e:
            logger.error(f"Get model info error: {e}")
            return {
                'error': str(e),
                'embedding_model': {'name': self.embedding_model, 'available': False},
                'generation_model': {'name': self.generation_model, 'available': False}
            }