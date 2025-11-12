#!/usr/bin/env python3
import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test():
    compressor = TaskOptimizedCompression()
    files = {
        'test.py': 'def hello():\n    return "world"'
    }
    try:
        result = await compressor.amplify_context('generate code', files)
        print(f"Success! Compression: {result.amplification_factor}x")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test())
