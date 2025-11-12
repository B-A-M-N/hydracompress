#!/usr/bin/env python3
"""
Manifest Roundtrip Validation
Proves the complete compression → manifest → decompression pipeline works
"""

import json
import re
from typing import Dict, Tuple
from core.compression_manifest import CompressionManifest, ManifestAwareCompressor


def create_test_codebase() -> Dict[str, str]:
    """Create a simple test codebase"""
    
    return {
        'main.py': """import sys
import json
from utils import process_data

def main():
    data = {'key': 'value'}
    result = process_data(data)
    print(json.dumps(result))
    return result

if __name__ == "__main__":
    main()
""",
        
        'utils.py': """def process_data(data):
    if not data:
        return None
    processed = {}
    for key, value in data.items():
        processed[key.upper()] = str(value).upper()
    return processed

def validate_data(data):
    return isinstance(data, dict) and len(data) > 0
""",
        
        'models.py': """class DataModel:
    def __init__(self, name):
        self.name = name
        self.data = {}
    
    def add_item(self, key, value):
        self.data[key] = value
    
    def get_item(self, key):
        return self.data.get(key)

class UserModel(DataModel):
    def __init__(self, username):
        super().__init__(username)
        self.is_active = True
    
    def deactivate(self):
        self.is_active = False
"""
    }


class RoundtripValidator:
    """Validates complete roundtrip with manifest"""
    
    def __init__(self):
        self.compressor = ManifestAwareCompressor()
        self.stats = {}
    
    def validate(self, original_files: Dict[str, str]) -> Dict:
        """Perform complete roundtrip validation"""
        
        print("\n🔄 MANIFEST ROUNDTRIP VALIDATION")
        print("=" * 70)
        
        # Step 1: Compress with manifest
        print("\n📦 Step 1: Compressing with manifest...")
        monoscript_with_manifest, manifest = self.compressor.compress_with_manifest(original_files)
        
        print(f"   Original files: {len(original_files)}")
        print(f"   Original size: {sum(len(c) for c in original_files.values())} chars")
        print(f"   Monoscript size: {len(monoscript_with_manifest)} chars")
        print(f"   Patterns extracted: {len(manifest.pattern_dictionary)}")
        
        # Show manifest size
        manifest_json = manifest.to_json()
        print(f"   Manifest size (JSON): {len(manifest_json)} chars")
        
        # Check if manifest is compressed
        if '# MANIFEST_COMPRESSED' in monoscript_with_manifest:
            print("   ✅ Manifest is compressed with zlib + base64")
            
            # Calculate compressed size
            import base64, zlib
            compressed = zlib.compress(manifest_json.encode())
            encoded = base64.b64encode(compressed).decode()
            print(f"   Compressed manifest: {len(encoded)} chars ({len(manifest_json)/len(encoded):.1f}x compression)")
        else:
            print("   ⚠️ Manifest is uncompressed")
        
        # Step 2: Extract manifest
        print("\n🔍 Step 2: Extracting manifest from monoscript...")
        clean_monoscript, extracted_manifest = CompressionManifest.extract_from_monoscript(monoscript_with_manifest)
        
        if extracted_manifest:
            print("   ✅ Manifest extracted successfully")
            print(f"   Files in manifest: {len(extracted_manifest.file_metadata)}")
            print(f"   Patterns in manifest: {len(extracted_manifest.pattern_dictionary)}")
        else:
            print("   ❌ Failed to extract manifest")
            return {'success': False}
        
        # Step 3: Decompress using manifest
        print("\n📂 Step 3: Decompressing with manifest...")
        recovered_files = self.compressor.decompress_with_manifest(monoscript_with_manifest)
        
        print(f"   Files recovered: {len(recovered_files)}")
        for filename in recovered_files:
            print(f"     - {filename}")
        
        # Step 4: Validate recovery
        print("\n✅ Step 4: Validating recovery...")
        
        perfect = 0
        structural = 0
        failed = 0
        
        for filename, original in original_files.items():
            if filename not in recovered_files:
                print(f"   ❌ {filename}: Not recovered")
                failed += 1
                continue
            
            recovered = recovered_files[filename]
            
            # Check exact match
            if original.strip() == recovered.strip():
                print(f"   ✅ {filename}: Perfect recovery")
                perfect += 1
            else:
                # Check structural preservation
                orig_classes = set(re.findall(r'class\s+(\w+)', original))
                rec_classes = set(re.findall(r'class\s+(\w+)', recovered))
                
                orig_funcs = set(re.findall(r'def\s+(\w+)', original))
                rec_funcs = set(re.findall(r'def\s+(\w+)', recovered))
                
                if orig_classes == rec_classes and orig_funcs == rec_funcs:
                    print(f"   ⚠️ {filename}: Structure preserved")
                    structural += 1
                else:
                    print(f"   ❌ {filename}: Recovery failed")
                    failed += 1
        
        # Calculate metrics
        recovery_rate = (perfect + structural * 0.5) / len(original_files) * 100
        
        self.stats = {
            'files_original': len(original_files),
            'files_recovered': len(recovered_files),
            'perfect_recovery': perfect,
            'structural_preservation': structural,
            'failed': failed,
            'recovery_rate': recovery_rate,
            'manifest_size_json': len(manifest_json),
            'manifest_size_compressed': len(encoded) if '# MANIFEST_COMPRESSED' in monoscript_with_manifest else len(manifest_json),
            'monoscript_size': len(clean_monoscript),
            'total_size': len(monoscript_with_manifest),
            'compression_ratio': manifest.overall_compression_ratio
        }
        
        return self.stats
    
    def display_results(self):
        """Display validation results"""
        
        if not self.stats:
            print("No stats available")
            return
        
        s = self.stats
        
        print("\n" + "=" * 70)
        print("📊 ROUNDTRIP VALIDATION RESULTS")
        print("=" * 70)
        
        # Recovery metrics
        print("\n🔄 Recovery Metrics:")
        print(f"   Files: {s['files_recovered']}/{s['files_original']}")
        print(f"   Perfect recovery: {s['perfect_recovery']}/{s['files_original']}")
        print(f"   Structural preservation: {s['structural_preservation']}/{s['files_original']}")
        print(f"   Failed: {s['failed']}/{s['files_original']}")
        print(f"   Recovery rate: {s['recovery_rate']:.1f}%")
        
        # Size metrics
        print("\n📦 Size Metrics:")
        print(f"   Monoscript: {s['monoscript_size']} chars")
        print(f"   Manifest (JSON): {s['manifest_size_json']} chars")
        print(f"   Manifest (compressed): {s['manifest_size_compressed']} chars")
        manifest_compression = s['manifest_size_json'] / s['manifest_size_compressed']
        print(f"   Manifest compression: {manifest_compression:.1f}x")
        print(f"   Total size: {s['total_size']} chars")
        print(f"   Overall compression: {s['compression_ratio']:.2f}x")
        
        # Overhead analysis
        manifest_overhead = (s['manifest_size_compressed'] / s['monoscript_size']) * 100
        print(f"\n💾 Overhead Analysis:")
        print(f"   Manifest overhead: {manifest_overhead:.1f}%")
        print(f"   Effective compression: {s['compression_ratio']:.2f}x")
        
        # Final verdict
        print("\n" + "=" * 70)
        print("🎯 FINAL VERDICT")
        print("=" * 70)
        
        if s['recovery_rate'] >= 90:
            print("✅ EXCELLENT: Full roundtrip validation successful!")
            print("   The manifest enables perfect decompression")
            print(f"   {s['recovery_rate']:.1f}% recovery with {manifest_overhead:.1f}% overhead")
        elif s['recovery_rate'] >= 75:
            print("⚠️ GOOD: Roundtrip mostly successful")
            print("   Most files recovered with structure preserved")
        else:
            print("❌ NEEDS WORK: Roundtrip validation failed")
            print("   Recovery rate too low for production")
        
        print(f"\n📈 Key Metrics:")
        print(f"   Recovery: {s['recovery_rate']:.1f}%")
        print(f"   Compression: {s['compression_ratio']:.2f}x")
        print(f"   Manifest size: {s['manifest_size_compressed']} chars ({manifest_compression:.1f}x compressed)")


def main():
    """Run roundtrip validation"""
    
    # Create test codebase
    test_files = create_test_codebase()
    
    # Run validation
    validator = RoundtripValidator()
    stats = validator.validate(test_files)
    
    # Display results
    validator.display_results()
    
    # Test at scale
    print("\n" + "=" * 70)
    print("📈 PROJECTIONS AT SCALE")
    print("=" * 70)
    
    if stats['recovery_rate'] > 0:
        # Calculate projections
        files_100 = 100
        files_1000 = 1000
        files_10000 = 10000
        
        avg_file_size = sum(len(c) for c in test_files.values()) / len(test_files)
        manifest_per_file = stats['manifest_size_compressed'] / len(test_files)
        
        print(f"\nAssuming {avg_file_size:.0f} chars per file:")
        print(f"Manifest overhead: {manifest_per_file:.0f} chars per file")
        
        for num_files in [files_100, files_1000, files_10000]:
            total_original = num_files * avg_file_size
            total_manifest = num_files * manifest_per_file
            total_compressed = total_original / stats['compression_ratio']
            total_with_manifest = total_compressed + total_manifest
            effective_compression = total_original / total_with_manifest
            
            print(f"\n{num_files:,} files:")
            print(f"   Original: {total_original/1024:.1f} KB")
            print(f"   Compressed: {total_compressed/1024:.1f} KB")
            print(f"   Manifest: {total_manifest/1024:.1f} KB")
            print(f"   Total: {total_with_manifest/1024:.1f} KB")
            print(f"   Effective compression: {effective_compression:.1f}x")
            print(f"   Storage saved: {(total_original - total_with_manifest)/1024:.1f} KB ({(1 - total_with_manifest/total_original)*100:.1f}%)")
    
    return stats['recovery_rate'] if stats else 0


if __name__ == "__main__":
    recovery_rate = main()
    print(f"\n🏁 Final Recovery Rate: {recovery_rate:.1f}%")