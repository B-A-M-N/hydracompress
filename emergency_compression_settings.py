
# EMERGENCY COMPRESSION SETTINGS
# Previous: 298x compression destroying 99.7% of content
# New: Max 2-5x compression preserving content

class EmergencyCompressionSettings:
    """Emergency settings to prevent content destruction"""
    
    # HARD LIMITS - DO NOT EXCEED
    MAX_TOTAL_COMPRESSION = 2.0  # Was achieving 298x!
    MAX_STAGE_COMPRESSION = 1.5  # Per stage limit
    
    # MINIMUM CONTENT RETENTION
    MIN_CONTENT_RETENTION = 0.7  # Keep 70% minimum (was 0.3%!)
    MIN_SYNTACTIC_FIDELITY = 0.75  # Abort if below
    MIN_SEMANTIC_FIDELITY = 0.85  # Abort if below
    
    # DISABLE AGGRESSIVE FEATURES
    ENABLE_MULTI_MODAL = False  # This was destroying everything
    ENABLE_PATTERN_EXTRACTION = False  # Replacing 99% with patterns
    ENABLE_META_EMBEDDINGS = False  # Not for code generation
    
    # FOR CODE GENERATION
    CODE_GENERATION_MODE = {
        'max_compression': 1.2,  # Almost no compression
        'preserve_structure': True,
        'preserve_syntax': True,
        'preserve_comments': True,
        'decompression_before_llm': True  # CRITICAL!
    }
    
    # PATTERN EXTRACTION LIMITS (if enabled)
    PATTERN_SETTINGS = {
        'enabled': False,  # OFF for now
        'max_pattern_replacement': 0.1,  # Max 10% can be patterns
        'min_pattern_length': 50,  # Don't replace small patterns
        'preserve_keywords': True,
        'preserve_structure': True
    }

EMERGENCY_SETTINGS = EmergencyCompressionSettings()
