#!/usr/bin/env python3
"""
Simple script to show compression metrics in backend
Run this to see character and token compression counts
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Install colorama if needed
try:
    from colorama import init, Fore, Style
except ImportError:
    print("Installing colorama for colored output...")
    os.system("pip3 install colorama")
    from colorama import init, Fore, Style

from core.hydracompress import HydraCompress
from core.compression_metrics_display import show_compression_summary

def test_with_metrics():
    """Test compression and show metrics"""
    
    print(f"{Fore.CYAN}{Style.BRIGHT}")
    print("="*80)
    print("🔍 COMPRESSION METRICS VIEWER")
    print("="*80)
    print(f"{Style.RESET_ALL}")
    
    # Initialize compressor
    print(f"{Fore.YELLOW}Initializing HydraCompress...{Style.RESET_ALL}")
    hydra = HydraCompress(enable_integrated_features=False)
    
    # Test files
    test_files = [
        ("example.py", '''
def calculate_fibonacci(n):
    """Calculate fibonacci number"""
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

def main():
    for i in range(10):
        print(f"Fibonacci({i}) = {calculate_fibonacci(i)}")

if __name__ == "__main__":
    main()
''' * 3),  # Repeat for more content
        
        ("data_processor.py", '''
class DataProcessor:
    def __init__(self):
        self.data = []
        
    def process(self, item):
        # Process each item
        result = self.transform(item)
        self.data.append(result)
        return result
        
    def transform(self, item):
        return item * 2
''' * 5),
        
        ("config.json", '''
{
    "compression": {
        "max_ratio": 2.0,
        "min_retention": 0.7,
        "safe_mode": true
    },
    "features": {
        "multi_modal": false,
        "pattern_extraction": true,
        "meta_embeddings": false
    }
}
''' * 2)
    ]
    
    print(f"\n{Fore.YELLOW}Compressing {len(test_files)} test files...{Style.RESET_ALL}\n")
    
    for filename, content in test_files:
        print(f"{Fore.WHITE}Processing: {filename}{Style.RESET_ALL}")
        result = hydra.compress(content, filename=filename)
        # Metrics will be displayed automatically by the display module
        print()  # Add spacing
    
    # Show summary
    show_compression_summary()
    
    print(f"\n{Fore.GREEN}{Style.BRIGHT}✅ Metrics display complete!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Character and token counts are shown above for each file.{Style.RESET_ALL}")

if __name__ == "__main__":
    test_with_metrics()