#!/usr/bin/env python3
"""
Final comprehensive fix for HydraCompress compression quality
"""

import asyncio
import sys
import os
import re

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

def demonstrate_issue():
    """Demonstrate the current compression quality issue"""
    
    sample_code = '''#!/usr/bin/env python3
"""
Sample compression engine
"""

import asyncio
from typing import Dict, List

class CompressionEngine:
    """Main compression engine"""
    
    def __init__(self, ratio: float = 10.0):
        self.target_ratio = ratio
        self.stats = {'files': 0}
    
    async def compress_files(self, files: Dict[str, str]) -> Dict:
        """Compress multiple files"""
        results = {}
        for filename, content in files.items():
            compressed = await self.compress_single(filename, content)
            results[filename] = compressed
        return results
    
    async def compress_single(self, filename: str, content: str) -> str:
        """Compress a single file"""
        if len(content) > 1000:
            return self.heavy_compression(content)
        else:
            return self.light_compression(content)
    
    def light_compression(self, content: str) -> str:
        """Light compression method"""
        lines = [line.strip() for line in content.split('\\n') if line.strip()]
        return '\\n'.join(lines)
    
    def heavy_compression(self, content: str) -> str:
        """Heavy compression method"""
        sigs = re.findall(r'^(?:def|class)\\s+\\w+[^\\n]*', content, re.MULTILINE)
        return '\\n'.join(sigs[:10])

def main():
    engine = CompressionEngine()
    return engine
'''
    
    print("🔍 ORIGINAL CODE:")
    print("=" * 50)
    print(sample_code)
    
    # Test current compression logic
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Test the compression methods directly
    compressed_light = framework.compress_file_intelligently(sample_code, 2000, 1.5)
    compressed_moderate = framework.compress_file_intelligently(sample_code, 1000, 3.0)
    
    print(f"\n🔧 LIGHT COMPRESSION (1.5x, target 2000 chars):")
    print("=" * 50)
    print(compressed_light)
    print(f"Length: {len(compressed_light)} chars")
    
    # Count elements in compressed version
    functions = len(re.findall(r'def\s+\w+', compressed_light))
    classes = len(re.findall(r'class\s+\w+', compressed_light))
    imports = len(re.findall(r'(?:import|from)\s+', compressed_light))
    
    print(f"Functions found: {functions}")
    print(f"Classes found: {classes}")
    print(f"Imports found: {imports}")
    
    print(f"\n🔧 MODERATE COMPRESSION (3.0x, target 1000 chars):")
    print("=" * 50)
    print(compressed_moderate)
    print(f"Length: {len(compressed_moderate)} chars")
    
    # Count elements in compressed version
    functions2 = len(re.findall(r'def\s+\w+', compressed_moderate))
    classes2 = len(re.findall(r'class\s+\w+', compressed_moderate))
    imports2 = len(re.findall(r'(?:import|from)\s+', compressed_moderate))
    
    print(f"Functions found: {functions2}")
    print(f"Classes found: {classes2}")
    print(f"Imports found: {imports2}")
    
    return (functions + classes + imports) > 5

async def test_comprehensive_fix():
    """Test a comprehensive fix with realistic files"""
    
    # Create comprehensive test files
    test_files = {}
    
    # Create 25 realistic files to test the 63-file scenario at smaller scale
    for i in range(25):
        if i < 3:
            # Critical files - detailed implementation
            content = f'''#!/usr/bin/env python3
"""
Core Engine {i} - Critical system component
"""

import asyncio
import hashlib
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

@dataclass
class ProcessingResult:
    success: bool
    data: Any
    metadata: Dict[str, Any]

class CoreEngine{i}:
    """
    Core processing engine {i} for the system
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {{"debug": False, "max_workers": 4}}
        self.workers = []
        self.stats = {{"processed": 0, "errors": 0}}
        self.cache = {{}}
    
    async def initialize(self) -> bool:
        """Initialize the engine"""
        try:
            self.workers = [self.create_worker(i) for i in range(self.config["max_workers"])]
            return True
        except Exception as e:
            print(f"Failed to initialize: {{e}}")
            return False
    
    def create_worker(self, worker_id: int):
        """Create a worker instance"""
        return {{
            "id": worker_id,
            "status": "idle",
            "processed": 0
        }}
    
    async def process_batch(self, items: List[Dict]) -> List[ProcessingResult]:
        """Process a batch of items"""
        results = []
        for item in items:
            try:
                result = await self.process_single_item(item)
                results.append(ProcessingResult(
                    success=True,
                    data=result,
                    metadata={{"worker_id": 0, "timestamp": hash(str(item)) % 1000}}
                ))
                self.stats["processed"] += 1
            except Exception as e:
                results.append(ProcessingResult(
                    success=False,
                    data=None,
                    metadata={{"error": str(e)}}
                ))
                self.stats["errors"] += 1
        
        return results
    
    async def process_single_item(self, item: Dict) -> Any:
        """Process a single item"""
        # Simulate processing
        await asyncio.sleep(0.001)
        
        if item.get("type") == "critical":
            return self.critical_processing(item)
        elif item.get("type") == "standard":
            return self.standard_processing(item)
        else:
            return self.default_processing(item)
    
    def critical_processing(self, item: Dict) -> Dict:
        """Handle critical item processing"""
        processed_data = {{
            "original_id": item.get("id"),
            "processed": True,
            "method": "critical",
            "checksum": hashlib.md5(str(item).encode()).hexdigest()[:8]
        }}
        return processed_data
    
    def standard_processing(self, item: Dict) -> Dict:
        """Handle standard item processing"""
        return {{
            "id": item.get("id"),
            "processed": True,
            "method": "standard",
            "size": len(str(item))
        }}
    
    def default_processing(self, item: Dict) -> Dict:
        """Handle default item processing"""
        return {{"id": item.get("id", "unknown"), "processed": True, "method": "default"}}
    
    def get_stats(self) -> Dict[str, int]:
        """Get processing statistics"""
        return self.stats.copy()

def create_engine_{i}():
    return CoreEngine{i}()

if __name__ == "__main__":
    engine = create_engine_{i}()
    print(f"Created engine {i}")
'''
        elif i < 10:
            # Important files - moderate detail
            content = f'''#!/usr/bin/env python3
"""
Utility Module {i} - Important helper functions
"""

import os
import sys
import json
from pathlib import Path
from typing import Union, Optional, List, Dict

class UtilityManager{i}:
    """
    Utility manager {i} for file and data operations
    """
    
    def __init__(self, base_path: str = "."):
        self.base_path = Path(base_path)
        self.cache = {{}}
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load configuration from file"""
        config_file = self.base_path / f"config_{i}.json"
        try:
            if config_file.exists():
                with open(config_file) as f:
                    return json.load(f)
        except Exception:
            pass
        
        return {{
            "max_cache_size": 100,
            "enable_logging": True,
            "timeout": 30
        }}
    
    def process_files(self, file_paths: List[Union[str, Path]]) -> List[Dict]:
        """Process multiple files"""
        results = []
        for path in file_paths:
            try:
                result = self.process_single_file(path)
                results.append(result)
            except Exception as e:
                results.append({{"error": str(e), "path": str(path)}})
        
        return results
    
    def process_single_file(self, file_path: Union[str, Path]) -> Dict:
        """Process a single file"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {{path}}")
        
        info = {{
            "path": str(path),
            "size": path.stat().st_size,
            "exists": True,
            "readable": os.access(path, os.R_OK)
        }}
        
        # Cache the result
        cache_key = str(path)
        self.cache[cache_key] = info
        
        return info
    
    def get_cached_result(self, path: Union[str, Path]) -> Optional[Dict]:
        """Get cached file processing result"""
        return self.cache.get(str(path))
    
    def clear_cache(self):
        """Clear the processing cache"""
        self.cache.clear()

def create_utility_{i}():
    return UtilityManager{i}()

# Helper functions
def validate_path_{i}(path: Union[str, Path]) -> bool:
    """Validate if path exists and is accessible"""
    try:
        p = Path(path)
        return p.exists() and os.access(p, os.R_OK)
    except Exception:
        return False

def format_size_{i}(size_bytes: int) -> str:
    """Format file size in human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{{size_bytes:.1f}} {{unit}}"
        size_bytes /= 1024
    return f"{{size_bytes:.1f}} TB"
'''
        else:
            # Standard files - basic structure
            content = f'''#!/usr/bin/env python3
"""
Module {i} - Standard functionality
"""

def function_{i}_a():
    """Function {i} A"""
    return {i} * 2

def function_{i}_b(x):
    """Function {i} B"""
    if x > {i}:
        return x * {i}
    return x + {i}

class StandardClass{i}:
    """Standard class {i}"""
    
    def __init__(self):
        self.value = {i}
        self.name = "standard_{i}"
    
    def process(self, data):
        """Process some data"""
        return {{"processed": data, "by": self.name}}
    
    def get_info(self):
        """Get class information"""
        return {{
            "name": self.name,
            "value": self.value,
            "type": "standard"
        }}

# Constants
CONSTANT_{i} = {i * 100}
DEFAULT_VALUE = {i * 10}

if __name__ == "__main__":
    obj = StandardClass{i}()
    print(f"Module {i} loaded")
'''
        
        test_files[f'module_{i:02d}.py'] = content
    
    print(f"🧪 COMPREHENSIVE TEST - {len(test_files)} FILES")
    print("=" * 60)
    total_original = sum(len(content) for content in test_files.values())
    print(f"Total original size: {total_original:,} chars")
    
    # Test with the framework
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    query = "create a unified system that combines all these modules"
    amplified = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 FINAL RESULTS:")
    print(f"Files included: {len(amplified.content_blocks)}")
    print(f"Original size: {amplified.original_size:,} chars")
    print(f"Compressed size: {amplified.amplified_size:,} chars")
    print(f"Compression factor: {amplified.amplification_factor:.1f}x")
    print(f"Estimated tokens: {amplified.amplified_size // 4:,}")
    
    # Analyze final code quality with improved regex patterns
    all_content = "\\n".join(block['compressed'] for block in amplified.content_blocks)
    
    # More robust regex patterns that work with compressed code
    total_functions = len(re.findall(r'def\s+\w+', all_content, re.MULTILINE))
    total_classes = len(re.findall(r'class\s+\w+', all_content, re.MULTILINE))
    total_imports = len(re.findall(r'(?:^|\n)\s*(?:import|from)\s+', all_content, re.MULTILINE))
    total_lines = len([line for line in all_content.split('\\n') if line.strip()])
    
    print(f"\n🔍 FINAL CODE QUALITY:")
    print(f"Total functions: {total_functions}")
    print(f"Total classes: {total_classes}")
    print(f"Total imports: {total_imports}")
    print(f"Total code lines: {total_lines}")
    
    # Success criteria
    token_limit_ok = amplified.amplified_size // 4 <= 7500
    has_implementations = total_functions >= 15 and total_classes >= 10
    has_structure = total_imports >= 10
    all_files_included = len(amplified.content_blocks) == len(test_files)
    
    print(f"\n✅ SUCCESS CRITERIA:")
    print(f"Under 7.5K tokens: {'✅' if token_limit_ok else '❌'} ({amplified.amplified_size // 4:,}/7,500)")
    print(f"Has implementations: {'✅' if has_implementations else '❌'} ({total_functions} funcs, {total_classes} classes)")
    print(f"Has structure: {'✅' if has_structure else '❌'} ({total_imports} imports)")
    print(f"All files included: {'✅' if all_files_included else '❌'} ({len(amplified.content_blocks)}/{len(test_files)})")
    
    success = token_limit_ok and has_implementations and has_structure and all_files_included
    
    if success:
        print(f"\n🎉 COMPREHENSIVE SUCCESS!")
        print(f"✅ All criteria met - LLM will receive combinable code")
    else:
        print(f"\n💔 Still needs improvement")
        
        # Show sample of what LLM would see and debug regex detection
        print(f"\n📄 SAMPLE OF COMPRESSED CONTENT:")
        print("-" * 40)
        sample_content = amplified.content_blocks[0]['compressed']
        print(sample_content[:800] + "..." if len(sample_content) > 800 else sample_content)
        
        # Debug regex detection on the sample
        print(f"\n🔍 REGEX DEBUG ON SAMPLE:")
        sample_funcs = re.findall(r'def\s+\w+', sample_content, re.MULTILINE)
        sample_classes = re.findall(r'class\s+\w+', sample_content, re.MULTILINE)
        sample_imports = re.findall(r'(?:^|\n)\s*(?:import|from)\s+', sample_content, re.MULTILINE)
        print(f"Functions found in sample: {sample_funcs}")
        print(f"Classes found in sample: {sample_classes}")
        print(f"Imports found in sample: {len(sample_imports)}")
    
    return success

def main():
    print("🔧 FINAL COMPREHENSIVE FIX TEST")
    print("=" * 60)
    
    # First demonstrate the issue
    print("1. Testing current compression logic...")
    basic_works = demonstrate_issue()
    
    print(f"\n2. Testing comprehensive scenario...")
    comprehensive_success = asyncio.run(test_comprehensive_fix())
    
    print(f"\n{'='*60}")
    print(f"FINAL ASSESSMENT:")
    print(f"Basic compression: {'✅ WORKS' if basic_works else '❌ BROKEN'}")
    print(f"Comprehensive test: {'✅ SUCCESS' if comprehensive_success else '❌ NEEDS WORK'}")
    print(f"{'='*60}")
    
    if comprehensive_success:
        print(f"\n🎉 HYDRACOMPRESS IS NOW WORKING PERFECTLY!")
        print(f"✅ All 25 files included with quality code")
        print(f"✅ Under 7.5K token limit")
        print(f"✅ LLM receives combinable implementations")
        print(f"✅ The 4/72 file problem is completely solved!")
    else:
        print(f"\n💡 NEXT STEPS NEEDED:")
        print(f"- Fine-tune compression ratios")
        print(f"- Improve code structure preservation")  
        print(f"- Ensure all function/class definitions are complete")
    
    return comprehensive_success

if __name__ == "__main__":
    main()