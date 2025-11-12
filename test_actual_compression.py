#!/usr/bin/env python3
"""
Test ACTUAL compression pipeline with real files
Verify that we're generating proper monoscripts, not placeholders
"""

import os
import re
from typing import Dict, List
from core.compression_manifest import ManifestAwareCompressor


def get_actual_project_files() -> Dict[str, str]:
    """Get REAL HydraCompress project files"""
    
    project_files = {}
    base_path = "/home/joker/hydracompress"
    
    # Key files to include
    important_files = [
        "core/compression_manifest.py",
        "core/intermediate_representation.py", 
        "core/universal_decomposer.py",
        "core/monoscript_cleaner.py",
        "core/monoscript_decomposer.py",
        "test_ir_compression.py",
        "test_manifest_roundtrip.py",
        "test_universal_language_support.py"
    ]
    
    for filepath in important_files:
        full_path = os.path.join(base_path, filepath)
        if os.path.exists(full_path):
            with open(full_path, 'r') as f:
                content = f.read()
                project_files[filepath] = content
                print(f"   ✅ Loaded {filepath}: {len(content)} chars")
        else:
            print(f"   ❌ Missing {filepath}")
    
    return project_files


def verify_monoscript_content(monoscript: str, original_files: Dict[str, str]) -> Dict:
    """Verify the monoscript contains actual code, not placeholders"""
    
    verification = {
        'total_size': len(monoscript),
        'file_markers': [],
        'suspicious_content': [],
        'actual_code_found': [],
        'placeholder_detected': False,
        'truncated': False
    }
    
    # Check for file markers
    file_pattern = r'#\s*===\s*([\w/\.]+)\s*==='
    markers = re.findall(file_pattern, monoscript)
    verification['file_markers'] = markers
    
    # Check for suspicious placeholder content
    suspicious_patterns = [
        r'ZlibCompressor',  # Not in our project
        r'BrotliCompressor',  # Not in our project  
        r'class\s+GenericCompressor',  # Generic placeholder
        r'#\s*\.\.\.',  # Truncation marker
        r'qwen\d+\.\d+-coder',  # Other AI model
        r'tutorial',  # Tutorial code
        r'example'  # Example code
    ]
    
    for pattern in suspicious_patterns:
        if re.search(pattern, monoscript, re.IGNORECASE):
            verification['suspicious_content'].append(pattern)
            verification['placeholder_detected'] = True
    
    # Check for actual project code
    actual_patterns = [
        r'class\s+CompressionManifest',
        r'class\s+IRNode',
        r'class\s+UniversalMonoscriptDecomposer',
        r'class\s+MonoscriptCleaner',
        r'def\s+compress_with_manifest'
    ]
    
    for pattern in actual_patterns:
        if re.search(pattern, monoscript):
            verification['actual_code_found'].append(pattern)
    
    # Check if truncated
    if monoscript.strip().endswith('...') or '# ...' in monoscript:
        verification['truncated'] = True
    
    # Calculate coverage
    verification['files_included'] = len(markers)
    verification['files_expected'] = len(original_files)
    verification['coverage_percent'] = (len(markers) / len(original_files) * 100) if original_files else 0
    
    return verification


def test_real_compression():
    """Test compression with actual project files"""
    
    print("🔬 TESTING ACTUAL COMPRESSION PIPELINE")
    print("=" * 70)
    
    # Step 1: Load real files
    print("\n📁 Step 1: Loading actual HydraCompress files...")
    files = get_actual_project_files()
    
    if not files:
        print("   ❌ No files loaded!")
        return False
    
    print(f"\n   Loaded {len(files)} files")
    total_size = sum(len(content) for content in files.values())
    print(f"   Total size: {total_size:,} chars")
    
    # Step 2: Compress with manifest
    print("\n🗜️ Step 2: Compressing with manifest...")
    compressor = ManifestAwareCompressor()
    
    try:
        monoscript, manifest = compressor.compress_with_manifest(files)
        print(f"   ✅ Compression successful")
        print(f"   Monoscript size: {len(monoscript)} chars")
        print(f"   Patterns extracted: {len(manifest.pattern_dictionary)}")
        print(f"   Compression ratio: {manifest.overall_compression_ratio:.2f}x")
    except Exception as e:
        print(f"   ❌ Compression failed: {e}")
        return False
    
    # Step 3: Verify monoscript content
    print("\n🔍 Step 3: Verifying monoscript content...")
    verification = verify_monoscript_content(monoscript, files)
    
    print(f"   Monoscript size: {verification['total_size']} chars")
    print(f"   Files included: {verification['files_included']}/{verification['files_expected']}")
    print(f"   Coverage: {verification['coverage_percent']:.1f}%")
    
    if verification['actual_code_found']:
        print(f"   ✅ Actual code found: {len(verification['actual_code_found'])} patterns")
        for pattern in verification['actual_code_found'][:3]:
            print(f"      - {pattern}")
    else:
        print(f"   ❌ No actual project code found!")
    
    if verification['suspicious_content']:
        print(f"   ⚠️ Suspicious content detected:")
        for content in verification['suspicious_content']:
            print(f"      - {content}")
    
    if verification['truncated']:
        print(f"   ❌ Monoscript appears truncated!")
    
    # Step 4: Show sample of actual monoscript
    print("\n📄 Step 4: Monoscript sample (first 1000 chars):")
    print("-" * 70)
    sample = monoscript[:1000]
    print(sample)
    if len(monoscript) > 1000:
        print(f"... ({len(monoscript) - 1000} more chars)")
    
    # Step 5: Test decompression
    print("\n🔄 Step 5: Testing decompression...")
    try:
        recovered = compressor.decompress_with_manifest(monoscript)
        
        recovery_success = 0
        for filename in files:
            if filename in recovered:
                if files[filename].strip() == recovered[filename].strip():
                    recovery_success += 1
                    print(f"   ✅ {filename}: Perfect recovery")
                else:
                    print(f"   ⚠️ {filename}: Partial recovery")
            else:
                print(f"   ❌ {filename}: Not recovered")
        
        recovery_rate = recovery_success / len(files) * 100 if files else 0
    except Exception as e:
        print(f"   ❌ Decompression failed: {e}")
        recovery_rate = 0
    
    # Final assessment
    print("\n" + "=" * 70)
    print("📊 ASSESSMENT")
    print("=" * 70)
    
    success = True
    
    if verification['placeholder_detected']:
        print("❌ FAILURE: Placeholder/generic code detected")
        success = False
    elif verification['truncated']:
        print("❌ FAILURE: Monoscript truncated")
        success = False
    elif verification['coverage_percent'] < 90:
        print(f"❌ FAILURE: Only {verification['coverage_percent']:.1f}% coverage")
        success = False
    elif recovery_rate < 80:
        print(f"⚠️ WARNING: Recovery rate only {recovery_rate:.1f}%")
    else:
        print(f"✅ SUCCESS: Real compression working!")
        print(f"   - {verification['files_included']} files compressed")
        print(f"   - {len(verification['actual_code_found'])} actual patterns found")
        print(f"   - {recovery_rate:.1f}% recovery rate")
        print(f"   - {manifest.overall_compression_ratio:.2f}x compression")
    
    return success


def diagnose_generation_issue():
    """Diagnose why generation might be failing"""
    
    print("\n🔧 DIAGNOSTICS")
    print("=" * 70)
    
    # Check file access
    print("\n📁 File Access Check:")
    test_files = [
        "/home/joker/hydracompress/core/compression_manifest.py",
        "/home/joker/hydracompress/core/intermediate_representation.py"
    ]
    
    for filepath in test_files:
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"   ✅ {filepath}: {size} bytes")
        else:
            print(f"   ❌ {filepath}: NOT FOUND")
    
    # Check memory/processing
    print("\n💾 System Check:")
    try:
        # Try to load and compress a large file
        large_file = "/home/joker/hydracompress/core/intermediate_representation.py"
        if os.path.exists(large_file):
            with open(large_file, 'r') as f:
                content = f.read()
            print(f"   ✅ Can read large files ({len(content)} chars)")
            
            # Try compression
            compressor = ManifestAwareCompressor()
            test_compress, _ = compressor.compress_with_manifest({'test.py': content})
            print(f"   ✅ Can compress ({len(test_compress)} chars output)")
    except Exception as e:
        print(f"   ❌ Processing issue: {e}")
    
    print("\n⚠️ COMMON ISSUES:")
    print("   1. Token limits causing truncation")
    print("   2. Multiple AI models interfering")
    print("   3. System generating placeholders instead of reading files")
    print("   4. Compression ratio too aggressive, losing code")


if __name__ == "__main__":
    # Run the actual compression test
    success = test_real_compression()
    
    if not success:
        # Run diagnostics if failed
        diagnose_generation_issue()
    
    print("\n" + "=" * 70)
    print(f"🏁 Test {'PASSED' if success else 'FAILED'}")