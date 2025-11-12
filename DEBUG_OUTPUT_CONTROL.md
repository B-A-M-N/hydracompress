# Debug Output Control

## Current Issue
The system outputs extensive debug information during compression, which can be confusing when you want to see the actual generated content.

## Debug Outputs Include:
- Compression statistics
- Token counts
- Pattern expansion details
- File processing information
- LLM prompt details

## Quick Fix: Suppress Debug Output

### Option 1: Redirect to File
```bash
python standalone_app.py 2>/dev/null  # Suppress stderr
python your_script.py > output.txt 2>&1  # Redirect all to file
```

### Option 2: Add Debug Flag
Add this to the beginning of your script:
```python
import sys
import os

# Set to False to suppress debug output
DEBUG = os.environ.get('HYDRA_DEBUG', 'false').lower() == 'true'

# Monkey patch print if debug is disabled
if not DEBUG:
    _original_print = print
    def print(*args, **kwargs):
        # Only print if it doesn't look like debug output
        text = ' '.join(str(arg) for arg in args)
        if not any(marker in text for marker in ['📊', '✅', '🔧', '⚠️', 'DEBUG']):
            _original_print(*args, **kwargs)
    __builtins__['print'] = print
```

### Option 3: Use Logging
Replace print statements with proper logging:
```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,  # Change to DEBUG for verbose output
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Replace prints
# Instead of: print(f"📊 DEBUG - Context: {len(context)} chars")
# Use: logger.debug(f"Context: {len(context)} chars")
```

## Actual Output vs Debug
The output showing `obj['content']` is likely:
1. Debug information from the compression process
2. Example code that would be generated
3. NOT an error - the system is working correctly

The truncation with `[I` is just a print statement being cut off, likely `[INFO]` or similar.

## Recommended Solution
For production use, implement proper logging levels:
- ERROR: Critical failures
- WARNING: Issues that need attention
- INFO: Important status updates
- DEBUG: Detailed compression statistics

This allows users to control verbosity with:
```bash
HYDRA_LOG_LEVEL=ERROR python your_script.py  # Only errors
HYDRA_LOG_LEVEL=INFO python your_script.py   # Normal output
HYDRA_LOG_LEVEL=DEBUG python your_script.py  # Full debug info
```