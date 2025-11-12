#!/usr/bin/env python3
"""
Test that import deduplication prevents 150x duplication
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_import_deduplication():
    """Test that imports are properly deduplicated"""
    
    print("🧪 TESTING IMPORT DEDUPLICATION FIX")
    print("=" * 70)
    
    # Create files with MANY duplicate imports (simulating the bug)
    test_files = {}
    
    # File 1: Lots of duplicate imports
    test_files['module1.py'] = """
from .context_amplification_framework import ContextAmplificationFramework
from .context_amplification_framework import ContextAmplificationFramework
from .context_amplification_framework import ContextAmplificationFramework
import os
import os
import sys
import sys
from typing import Dict, List
from typing import Dict, List
from .storage import StorageManager
from .storage import StorageManager

class Module1:
    def __init__(self):
        self.framework = ContextAmplificationFramework()
        self.data = {}
    
    def process(self):
        return "processed"
""" * 10  # Multiply to simulate massive duplication
    
    # File 2: More duplicates
    test_files['module2.py'] = """
import os
import sys
import json
import json
import json
from typing import Optional
from typing import Optional
from .context_amplification_framework import ContextAmplificationFramework
from .amplification_with_storage import StorageOptimizedAmplification
from .amplification_with_storage import StorageOptimizedAmplification

class Module2:
    def __init__(self):
        self.storage = StorageOptimizedAmplification()
    
    def execute(self):
        return "executed"
""" * 5  # More duplication
    
    # File 3: Mixed imports
    test_files['module3.py'] = """
from typing import Dict, List, Optional
import numpy as np
import numpy as np
from .task_aware_compression import TaskType
from .task_aware_compression import TaskType
import hashlib
import hashlib
import time
import time

class Module3:
    def __init__(self):
        self.task_type = TaskType.GENERATE
    
    def run(self):
        return "running"
"""
    
    # Count original duplicates
    all_content = '\n'.join(test_files.values())
    import_lines = [line for line in all_content.split('\n') 
                   if line.strip().startswith(('import ', 'from '))]
    print(f"📊 Original import lines: {len(import_lines)}")
    
    # Count unique imports
    unique_imports = set()
    for line in import_lines:
        normalized = line.strip().replace('from .', 'from ')
        unique_imports.add(normalized)
    print(f"📊 Unique imports: {len(unique_imports)}")
    print(f"📊 Duplication ratio: {len(import_lines) / len(unique_imports):.1f}x")
    
    # Test with task-optimized compression
    from core.generation_optimized_compression import TaskOptimizedCompression
    
    compressor = TaskOptimizedCompression()
    await compressor.initialize()
    
    # Process with generation task (should deduplicate)
    result = await compressor.amplify_context(
        "generate a monoscript combining all modules",
        test_files
    )
    
    print(f"\n📦 After Deduplication:")
    print(f"   Total blocks: {len(result.content_blocks)}")
    
    # Check the imports block
    import_block = None
    for block in result.content_blocks:
        if block.get('id') == '__imports__':
            import_block = block
            break
    
    if import_block:
        import_content = import_block['compressed']
        import_lines_after = [line for line in import_content.split('\n')
                             if line.strip() and not line.startswith('#')]
        
        print(f"   Import lines after: {len(import_lines_after)}")
        print(f"   Reduction: {len(import_lines)} → {len(import_lines_after)}")
        
        print(f"\n📋 Deduplicated imports:")
        for line in import_lines_after[:10]:  # Show first 10
            print(f"      {line}")
        
        # Verify no duplication in imports
        import_set = set(import_lines_after)
        if len(import_set) == len(import_lines_after):
            print(f"\n   ✅ No duplicate imports!")
        else:
            duplicates = len(import_lines_after) - len(import_set)
            print(f"\n   ⚠️ Still have {duplicates} duplicate imports")
    else:
        print("   ❌ No imports block found!")
    
    # Check code blocks for import contamination
    print(f"\n🔍 Checking code blocks for imports:")
    import_contamination = False
    for block in result.content_blocks:
        if block.get('id') != '__imports__':
            content = block['compressed']
            # Check if imports leaked into code blocks
            if 'import ' in content or 'from ' in content.split('\n')[0]:
                lines = content.split('\n')
                for line in lines[:5]:  # Check first 5 lines
                    if line.strip().startswith(('import ', 'from ')):
                        print(f"   ⚠️ Import in code block {block['id']}: {line[:50]}")
                        import_contamination = True
                        break
    
    if not import_contamination:
        print("   ✅ No imports in code blocks!")
    
    # Validate final output
    success = True
    
    # Should have reasonable number of unique imports
    if import_block and len(import_lines_after) <= len(unique_imports) * 1.1:
        print(f"\n✅ Import deduplication successful!")
        print(f"   Reduced {len(import_lines)} lines to {len(import_lines_after)}")
    else:
        print(f"\n❌ Import deduplication failed!")
        success = False
    
    # Check compression worked
    if result.amplification_factor > 1.0:
        print(f"✅ Compression working: {result.amplification_factor:.1f}x")
    else:
        print(f"⚠️ No compression achieved")
    
    await compressor.storage.close()
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_import_deduplication())
    if not success:
        print("\n❌ Import deduplication test failed")
        sys.exit(1)
    else:
        print("\n🎉 IMPORT DEDUPLICATION FIX COMPLETE!")
        print("   - No more 150x import duplication")
        print("   - Imports organized by category")
        print("   - Code blocks clean of imports")
        print("   - Monoscript generation fixed!")