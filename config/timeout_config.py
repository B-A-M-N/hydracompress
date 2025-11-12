"""
Timeout Configuration for HydraCompress
Optimized for resource-constrained environments
"""

# API Timeouts
OLLAMA_GENERATION_TIMEOUT = None  # No timeout for generation (resource-constrained)
OLLAMA_STATUS_CHECK_TIMEOUT = 2   # Quick timeout for status checks only
REDIS_TIMEOUT = 5                  # Redis operations should be fast
POSTGRES_TIMEOUT = 10              # Database operations timeout

# Generation Settings for Resource-Constrained Environments
GENERATION_CONFIG = {
    "allow_unlimited_time": True,      # Allow generations to run as long as needed
    "show_progress": True,              # Show progress indicators
    "chunk_on_memory_pressure": True,  # Break into smaller chunks if memory is low
    "retry_on_timeout": False,          # Don't retry - just let it run
}

# Resource Monitoring
RESOURCE_LIMITS = {
    "max_context_size": 32768,         # Maximum context window
    "compression_threshold": 10000,    # Compress context if larger than this
    "memory_warning_threshold": 0.8,   # Warn if memory usage > 80%
}

def get_timeout_for_operation(operation_type: str) -> int:
    """
    Get appropriate timeout for different operations
    
    Args:
        operation_type: Type of operation (generate, status, db, etc.)
    
    Returns:
        Timeout in seconds or None for no timeout
    """
    timeouts = {
        "generate": None,                  # No timeout for generation
        "status": OLLAMA_STATUS_CHECK_TIMEOUT,
        "redis": REDIS_TIMEOUT,
        "postgres": POSTGRES_TIMEOUT,
        "file_io": 30,
        "compression": None,               # Compression can take time
        "decompression": 60,
    }
    
    return timeouts.get(operation_type, 30)  # Default 30s for unknown operations

def format_timeout_message(operation: str) -> str:
    """
    Format user-friendly timeout message
    """
    if operation == "generate":
        return """
⏳ **Generation in Progress**

This may take several minutes on resource-constrained systems.
The model is working on your request...

Tips for faster generation:
• Use shorter prompts
• Reduce max tokens
• Enable compression for context
"""
    else:
        return f"⏱️ Operation '{operation}' is taking longer than expected..."