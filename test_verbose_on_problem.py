#!/usr/bin/env python3
"""
Test that verbose output shows automatically when there's a problem
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_normal():
    """Normal case - should be quiet"""
    print("\n" + "="*60)
    print("TEST 1: Normal case (should be quiet)")
    print("-"*60)
    
    test_files = {
        'module.py': '''
class Module:
    def __init__(self):
        self.data = []
    
    def process(self):
        return self.data
'''
    }
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate', test_files)
    print("✓ Normal case complete\n")

async def test_high_compression():
    """Force high compression - should show verbose output"""
    print("="*60)
    print("TEST 2: High compression (should show verbose debug)")
    print("-"*60)
    
    # Create many files with repetitive content to force >10x compression
    test_files = {}
    large_content = '''
import os
import sys
import json
import yaml
import requests
from typing import Dict, List, Optional, Any, Tuple, Set, Union
from dataclasses import dataclass, field
from collections import defaultdict, Counter, OrderedDict
from functools import lru_cache, wraps, partial
from itertools import chain, groupby, combinations
import logging
import asyncio
import threading
import multiprocessing

class VeryLargeClass:
    def __init__(self):
        self.a = 1
        self.b = 2
        self.c = 3
        self.d = 4
        self.e = 5
        self.f = 6
        self.g = 7
        self.h = 8
        self.i = 9
        self.j = 10
        
    def method1(self): pass
    def method2(self): pass
    def method3(self): pass
    def method4(self): pass
    def method5(self): pass
    def method6(self): pass
    def method7(self): pass
    def method8(self): pass
    def method9(self): pass
    def method10(self): pass
''' * 10  # Repeat to make it large
    
    for i in range(300):  # Many files
        test_files[f'module_{i}.py'] = large_content
    
    print(f"Created {len(test_files)} files, total size: {sum(len(c) for c in test_files.values()):,} chars")
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate', test_files)
    print("\n✓ High compression test complete")
    print("Should have shown detailed debug output above\n")

async def test_no_real_code():
    """Test with no real code - should trigger warning and verbose output"""
    print("="*60)
    print("TEST 3: No real code (should show warning + verbose)")
    print("-"*60)
    
    test_files = {}
    for i in range(50):
        test_files[f'empty_{i}.py'] = ''  # Completely empty
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate', test_files)
    print("\n✓ No real code test complete")
    print("Should have shown NO REAL CODE warning + debug output\n")

async def main():
    await test_normal()
    await test_high_compression()
    await test_no_real_code()
    
    print("="*60)
    print("SUMMARY:")
    print("1. Normal case should have been quiet")
    print("2. High compression should have shown full debug output")
    print("3. No real code should have shown warning + debug output")

if __name__ == "__main__":
    asyncio.run(main())