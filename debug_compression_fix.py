#!/usr/bin/env python3
"""
Debug the compression fix - verify we don't destroy content
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Create large test data similar to the 904K chars issue
large_files = {}
for i in range(72):  # 72 files like the issue
    large_files[f'file_{i:02d}.py'] = f'''
#!/usr/bin/env python3
"""
File {i} - Part of a large codebase
This represents a typical Python file in the project
"""

import os
import sys
import json
import asyncio
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime

class FileProcessor_{i}:
    """
    Process files for module {i}
    """
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path or f"config_{i}.json"
        self.data = []
        self.processed_count = 0
        self.error_count = 0
        self.start_time = None
        
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                print(f"Loaded config for module {i}")
                return config
            else:
                print(f"No config file found for module {i}, using defaults")
                return self.get_default_config()
        except Exception as e:
            print(f"Error loading config for module {i}: {{e}}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {{
            "module_id": {i},
            "max_items": 1000,
            "timeout": 30,
            "retry_attempts": 3,
            "log_level": "INFO",
            "output_dir": f"output_{i}",
            "temp_dir": f"temp_{i}",
            "cleanup_after": True
        }}
    
    async def process_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process a single item"""
        try:
            # Simulate processing time
            await asyncio.sleep(0.1)
            
            # Validate item
            if not item or not isinstance(item, dict):
                raise ValueError(f"Invalid item in module {i}")
            
            # Process the item
            processed_item = {{
                "original": item,
                "processed_at": datetime.now().isoformat(),
                "module_id": {i},
                "status": "processed",
                "checksum": hash(str(item))
            }}
            
            # Add some module-specific processing
            if {i} % 2 == 0:
                processed_item["even_module"] = True
                processed_item["doubled_value"] = item.get("value", 0) * 2
            else:
                processed_item["odd_module"] = True
                processed_item["tripled_value"] = item.get("value", 0) * 3
            
            self.processed_count += 1
            return processed_item
            
        except Exception as e:
            self.error_count += 1
            print(f"Error processing item in module {i}: {{e}}")
            return None
    
    async def process_batch(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process a batch of items"""
        self.start_time = datetime.now()
        print(f"Processing batch of {{len(items)}} items in module {i}")
        
        tasks = [self.process_item(item) for item in items]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out None results and exceptions
        valid_results = []
        for result in results:
            if result is not None and not isinstance(result, Exception):
                valid_results.append(result)
        
        print(f"Module {i} processed {{len(valid_results)}}/{{len(items)}} items successfully")
        return valid_results
    
    def save_results(self, results: List[Dict[str, Any]], output_file: str = None) -> bool:
        """Save results to file"""
        try:
            if not output_file:
                output_file = f"results_module_{i}.json"
            
            output_dir = f"output_{i}"
            os.makedirs(output_dir, exist_ok=True)
            
            full_path = os.path.join(output_dir, output_file)
            
            with open(full_path, 'w') as f:
                json.dump({{
                    "module_id": {i},
                    "total_results": len(results),
                    "processed_count": self.processed_count,
                    "error_count": self.error_count,
                    "processing_time": str(datetime.now() - self.start_time) if self.start_time else None,
                    "results": results
                }}, f, indent=2)
            
            print(f"Results saved to {{full_path}}")
            return True
            
        except Exception as e:
            print(f"Error saving results for module {i}: {{e}}")
            return False
    
    def cleanup(self):
        """Cleanup temporary files"""
        temp_dir = f"temp_{i}"
        if os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir)
            print(f"Cleaned up temp directory for module {i}")

# Main processing function for module {i}
async def main_module_{i}():
    """Main processing function for module {i}"""
    processor = FileProcessor_{i}()
    config = processor.load_config()
    
    # Generate test data
    test_items = []
    for j in range(10):
        test_items.append({{
            "id": f"item_{{j}}_module_{i}",
            "value": j * {i + 1},
            "category": "test_data",
            "priority": j % 3,
            "metadata": {{
                "created_by": f"module_{i}",
                "version": "1.0",
                "tags": [f"tag{{k}}" for k in range(j % 3 + 1)]
            }}
        }})
    
    # Process the items
    results = await processor.process_batch(test_items)
    
    # Save results
    processor.save_results(results)
    
    # Cleanup
    processor.cleanup()
    
    return results

if __name__ == "__main__":
    # Run the module
    results = asyncio.run(main_module_{i}())
    print(f"Module {i} completed with {{len(results)}} results")
'''

# Calculate original size
original_total = sum(len(content) for content in large_files.values())
print(f"📊 SIMULATED LARGE CODEBASE:")
print(f"   Files: {len(large_files)}")
print(f"   Total size: {original_total:,} chars")
print(f"   Estimated tokens: {original_total // 4:,}")

print(f"\n🧪 TESTING FIXED CONTEXT AMPLIFICATION...")

import asyncio

try:
    from core.context_amplification_framework import ContextAmplificationFramework
    
    async def test_fixed_amplification():
        framework = ContextAmplificationFramework()
        
        query = "combine all these files into a single comprehensive script"
        
        print(f"\n🔧 Testing with query: '{query}'")
        print(f"📋 Framework settings:")
        print(f"   Target amplification: {framework.TARGET_AMPLIFICATION}x")
        print(f"   Max amplification: {framework.MAX_AMPLIFICATION}x")
        print(f"   Min output size: {framework.MIN_OUTPUT_SIZE:,} chars")
        print(f"   Content preservation: {framework.CONTENT_PRESERVATION:.1%}")
        
        amplified = await framework.amplify_context(query, large_files)
        
        final_tokens = amplified.amplified_size // 4
        
        print(f"\n✨ AMPLIFICATION RESULTS:")
        print(f"   Original: {amplified.original_size:,} chars ({amplified.original_size // 4:,} tokens)")
        print(f"   Amplified: {amplified.amplified_size:,} chars ({final_tokens:,} tokens)")
        print(f"   Factor: {amplified.amplification_factor:.1f}x")
        
        # Check for content destruction
        content_preserved = amplified.amplified_size / amplified.original_size
        print(f"   Content preserved: {content_preserved:.1%}")
        
        if amplified.amplified_size >= framework.MIN_OUTPUT_SIZE:
            print(f"   ✅ ABOVE minimum size threshold")
        else:
            print(f"   ❌ BELOW minimum size threshold!")
        
        if amplified.amplification_factor <= framework.MAX_AMPLIFICATION:
            print(f"   ✅ WITHIN safe compression limits")
        else:
            print(f"   ❌ EXCEEDS safe compression limits!")
        
        if content_preserved >= framework.CONTENT_PRESERVATION:
            print(f"   ✅ ADEQUATE content preservation")
        else:
            print(f"   ❌ INSUFFICIENT content preservation!")
        
        # Show what the LLM would actually receive
        print(f"\n📋 CONTENT SAMPLE (first 500 chars):")
        if amplified.content_blocks:
            sample = amplified.content_blocks[0]['compressed'][:500]
            print(f"   {sample}...")
            
            # Check if it's just pattern IDs
            pattern_count = len([c for c in sample if c == '@'])
            if pattern_count > len(sample) // 10:
                print(f"   ⚠️ Looks like mostly pattern IDs ({pattern_count} @ symbols)")
            else:
                print(f"   ✅ Contains actual content")
        
        return amplified
    
    result = asyncio.run(test_fixed_amplification())
    
except ImportError as e:
    print(f"❌ Could not import framework: {e}")

print(f"\n📋 EXPECTED RESULTS:")
print(f"   Should compress from {original_total // 4:,} tokens to ~8,000 tokens")
print(f"   Should preserve at least 10% content (~{int(original_total * 0.1):,} chars)")
print(f"   Should not exceed 30x compression ratio")
print(f"   Should contain actual code, not just pattern references")