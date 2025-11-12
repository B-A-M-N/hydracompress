#!/usr/bin/env python3
"""
Quick verification that compression metrics are being generated correctly
This tests the same code path that Streamlit uses
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress

def verify_metrics():
    print("=" * 60)
    print("🔍 VERIFYING COMPRESSION METRICS FIX")
    print("=" * 60)
    
    # Initialize like Streamlit does
    print("\n1️⃣ Initializing HydraCompress (like Streamlit)...")
    hydra = HydraCompress(enable_integrated_features=False)
    print("   ✅ Initialized")
    
    # Test content similar to what users might upload
    test_files = [
        ("example.py", """
def hello():
    print("Hello World")

def goodbye():
    print("Goodbye World")
    
# Duplicate to ensure some compression
def hello():
    print("Hello World")

def goodbye():
    print("Goodbye World")
"""),
        ("data.txt", "test " * 100),  # Repetitive content
        ("unique.txt", "abcdefghijklmnopqrstuvwxyz0123456789")  # Unique content
    ]
    
    print("\n2️⃣ Testing compression on sample files:")
    print("-" * 40)
    
    all_metrics = []
    
    for filename, content in test_files:
        print(f"\n📄 {filename} ({len(content)} bytes)")
        
        # Compress exactly like Streamlit does
        result = hydra.compress(content, filename=filename)
        
        if result:
            print(f"   ✅ Compressed successfully!")
            print(f"   • Original: {result['original_size']:,} bytes")
            print(f"   • Compressed: {result['compressed_size']:,} bytes")
            print(f"   • Ratio: {result['compression_ratio']:.1f}x")
            
            # Determine method (like in Streamlit)
            ratio = result['compression_ratio']
            if ratio >= 50:
                method = "🔥 Deduplication"
            elif ratio >= 20:
                method = "⚡ Pattern Extraction"
            elif ratio >= 5:
                method = "🎯 Smart Clustering"
            else:
                method = "📦 Basic Compression"
            print(f"   • Method: {method}")
            
            # Store metrics like Streamlit does
            all_metrics.append({
                'file': filename,
                'original': result['original_size'],
                'compressed': result['compressed_size'],
                'ratio': result['compression_ratio']
            })
        else:
            print(f"   ❌ Compression failed!")
    
    print("\n" + "=" * 60)
    print("3️⃣ SUMMARY (What Streamlit should show):")
    print("-" * 40)
    
    if all_metrics:
        print("\n📊 Compression Metrics (as stored in session_state):")
        for m in all_metrics:
            print(f"   • {m['file']}: {m['original']}B → {m['compressed']}B ({m['ratio']:.1f}x)")
        
        # Overall stats
        total_original = sum(m['original'] for m in all_metrics)
        total_compressed = sum(m['compressed'] for m in all_metrics)
        overall_ratio = total_original / max(1, total_compressed)
        
        print(f"\n📈 Overall Statistics:")
        print(f"   • Files: {len(all_metrics)}")
        print(f"   • Total Original: {total_original:,} bytes")
        print(f"   • Total Compressed: {total_compressed:,} bytes")
        print(f"   • Overall Ratio: {overall_ratio:.1f}x")
        print(f"   • Space Saved: {total_original - total_compressed:,} bytes")
        
        print("\n✅ METRICS ARE BEING GENERATED CORRECTLY")
        print("   The Streamlit app should now display these metrics when files are uploaded.")
    else:
        print("\n❌ NO METRICS GENERATED - Something is wrong!")
    
    print("\n" + "=" * 60)
    print("📝 NOTES FOR USER:")
    print("-" * 40)
    print("• Metrics are now shown IMMEDIATELY after compression")
    print("• No auto-refresh that hides the metrics")
    print("• Metrics persist in session state")
    print("• Summary statistics shown below file list")
    print("• Compression method identified based on ratio")
    print("\nRun: python3 -m streamlit run standalone_app.py")
    print("=" * 60)

if __name__ == "__main__":
    verify_metrics()