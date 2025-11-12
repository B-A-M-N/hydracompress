import signal
import time
from functools import wraps
from typing import Any, Callable, Optional
import threading
import queue
import logging

logger = logging.getLogger(__name__)

class TimeoutHandler:
    """Handle timeouts for resource-constrained environments"""
    
    @staticmethod
    def timeout(seconds: int = 30, default: Any = None):
        """Decorator to add timeout to functions"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                result_queue = queue.Queue()
                exception_queue = queue.Queue()
                
                def target():
                    try:
                        result = func(*args, **kwargs)
                        result_queue.put(result)
                    except Exception as e:
                        exception_queue.put(e)
                
                thread = threading.Thread(target=target)
                thread.daemon = True
                thread.start()
                thread.join(timeout=seconds)
                
                if thread.is_alive():
                    logger.warning(f"Function {func.__name__} timed out after {seconds}s")
                    return default
                
                if not exception_queue.empty():
                    raise exception_queue.get()
                
                if not result_queue.empty():
                    return result_queue.get()
                
                return default
            
            return wrapper
        return decorator
    
    @staticmethod
    def chunked_processing(data: list, 
                          processor: Callable,
                          chunk_size: int = 100,
                          timeout_per_chunk: int = 10) -> list:
        """Process data in chunks with timeout per chunk"""
        results = []
        
        for i in range(0, len(data), chunk_size):
            chunk = data[i:i + chunk_size]
            
            @TimeoutHandler.timeout(seconds=timeout_per_chunk, default=[])
            def process_chunk():
                return processor(chunk)
            
            chunk_results = process_chunk()
            results.extend(chunk_results)
            
            # Small delay between chunks to prevent resource exhaustion
            time.sleep(0.1)
        
        return results

class ResourceManager:
    """Manage resources in constrained environments"""
    
    def __init__(self, 
                 max_memory_mb: int = 512,
                 max_processing_time: int = 60):
        self.max_memory_mb = max_memory_mb
        self.max_processing_time = max_processing_time
        self.start_time = time.time()
    
    def check_memory_usage(self) -> bool:
        """Check if memory usage is within limits"""
        try:
            import psutil
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            
            if memory_mb > self.max_memory_mb:
                logger.warning(f"Memory usage ({memory_mb:.1f}MB) exceeds limit ({self.max_memory_mb}MB)")
                return False
            return True
        except ImportError:
            # psutil not available, skip check
            return True
    
    def check_time_limit(self) -> bool:
        """Check if processing time is within limits"""
        elapsed = time.time() - self.start_time
        if elapsed > self.max_processing_time:
            logger.warning(f"Processing time ({elapsed:.1f}s) exceeds limit ({self.max_processing_time}s)")
            return False
        return True
    
    def is_within_limits(self) -> bool:
        """Check all resource limits"""
        return self.check_memory_usage() and self.check_time_limit()

class BatchProcessor:
    """Process data in batches with resource management"""
    
    def __init__(self, 
                 batch_size: int = 32,
                 timeout_per_batch: int = 5,
                 max_retries: int = 2):
        self.batch_size = batch_size
        self.timeout_per_batch = timeout_per_batch
        self.max_retries = max_retries
    
    def process_with_timeout(self, 
                            items: list,
                            processor: Callable,
                            fallback: Optional[Callable] = None) -> list:
        """Process items with timeout and fallback"""
        results = []
        failed_items = []
        
        for i in range(0, len(items), self.batch_size):
            batch = items[i:i + self.batch_size]
            
            for retry in range(self.max_retries):
                try:
                    # Try processing with timeout
                    @TimeoutHandler.timeout(seconds=self.timeout_per_batch, default=None)
                    def process_batch():
                        return [processor(item) for item in batch]
                    
                    batch_results = process_batch()
                    
                    if batch_results is not None:
                        results.extend(batch_results)
                        break
                    elif retry == self.max_retries - 1:
                        # Last retry failed, use fallback
                        if fallback:
                            logger.info(f"Using fallback for batch {i//self.batch_size}")
                            fallback_results = [fallback(item) for item in batch]
                            results.extend(fallback_results)
                        else:
                            failed_items.extend(batch)
                    else:
                        logger.warning(f"Retry {retry + 1} for batch {i//self.batch_size}")
                        time.sleep(0.5 * (retry + 1))  # Exponential backoff
                        
                except Exception as e:
                    logger.error(f"Error processing batch: {e}")
                    if fallback:
                        fallback_results = [fallback(item) for item in batch]
                        results.extend(fallback_results)
                    else:
                        failed_items.extend(batch)
            
            # Prevent resource exhaustion
            time.sleep(0.05)
        
        if failed_items:
            logger.warning(f"Failed to process {len(failed_items)} items")
        
        return results

class GenerationOptimizer:
    """Optimize generation for resource-constrained environments"""
    
    @staticmethod
    def optimize_prompt(prompt: str, max_length: int = 2000) -> str:
        """Optimize prompt length"""
        if len(prompt) <= max_length:
            return prompt
        
        # Truncate intelligently
        # Keep beginning and end, remove middle
        keep_start = max_length // 2
        keep_end = max_length // 2
        
        return f"{prompt[:keep_start]}\n...[truncated]...\n{prompt[-keep_end:]}"
    
    @staticmethod
    def optimize_context(context: str, max_tokens: int = 4000) -> str:
        """Optimize context for generation"""
        # Rough token estimation (4 chars per token)
        estimated_tokens = len(context) // 4
        
        if estimated_tokens <= max_tokens:
            return context
        
        # Compress context further
        max_chars = max_tokens * 4
        
        # Priority: keep pattern definitions and meta-patterns
        lines = context.split('\n')
        priority_lines = []
        other_lines = []
        
        for line in lines:
            if any(marker in line for marker in ['@func:', '@class:', '@meta:', '$']):
                priority_lines.append(line)
            else:
                other_lines.append(line)
        
        # Build optimized context
        optimized = '\n'.join(priority_lines)
        
        # Add other lines if space available
        for line in other_lines:
            if len(optimized) + len(line) < max_chars:
                optimized += '\n' + line
            else:
                break
        
        return optimized
    
    @staticmethod
    def chunked_generation(prompt: str,
                          generator: Callable,
                          chunk_size: int = 500,
                          timeout_per_chunk: int = 10) -> str:
        """Generate in chunks to avoid timeouts"""
        full_response = ""
        remaining_prompt = prompt
        
        while remaining_prompt:
            # Take a chunk
            chunk_prompt = remaining_prompt[:chunk_size]
            remaining_prompt = remaining_prompt[chunk_size:]
            
            # Generate with timeout
            @TimeoutHandler.timeout(seconds=timeout_per_chunk, default="")
            def generate_chunk():
                return generator(chunk_prompt)
            
            chunk_response = generate_chunk()
            full_response += chunk_response
            
            # Prevent resource exhaustion
            time.sleep(0.1)
        
        return full_response