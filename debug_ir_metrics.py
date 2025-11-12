#!/usr/bin/env python3
"""
Debug Dashboard for IR Metrics
Shows comprehensive metrics for the IR compression pipeline
"""

import json
from typing import Dict, Any
from test_ir_compression import IRCompressor, create_complex_codebase
from core.intermediate_representation import IRSystem


class IRMetricsDashboard:
    """Dashboard for displaying IR compression metrics"""
    
    def __init__(self):
        self.compressor = IRCompressor()
        self.metrics = {}
    
    def analyze_codebase(self, files: Dict[str, str]) -> Dict[str, Any]:
        """Perform comprehensive IR analysis"""
        
        print("\n" + "="*80)
        print("📊 IR METRICS DASHBOARD")
        print("="*80)
        
        # Compress with IR
        monoscript, manifest, stats = self.compressor.compress_with_ir(files)
        
        # Collect detailed metrics
        self.metrics = {
            'input': {
                'files': len(files),
                'total_size': sum(len(content) for content in files.values()),
                'avg_file_size': sum(len(content) for content in files.values()) / len(files)
            },
            'ir_analysis': {
                'total_nodes': stats['ir_nodes'],
                'languages': stats['languages'],
                'structures': stats['structures'],
                'global_patterns': stats['global_patterns'],
                'pattern_dict_size': stats['pattern_dict_size']
            },
            'compression': {
                'original_size': stats['original_size'],
                'compressed_size': stats['compressed_size'],
                'manifest_size': stats['with_manifest_size'] - stats['compressed_size'],
                'total_size': stats['with_manifest_size'],
                'compression_ratio': stats['compression_ratio'],
                'pattern_reuse': stats['pattern_reuse'],
                'ir_compression_gain': stats['ir_compression_gain']
            },
            'patterns': self._analyze_patterns(manifest),
            'efficiency': self._calculate_efficiency(stats)
        }
        
        return self.metrics
    
    def _analyze_patterns(self, manifest) -> Dict:
        """Analyze pattern usage and effectiveness"""
        
        patterns = manifest.pattern_info.values()
        if not patterns:
            return {}
        
        total_occurrences = sum(p.occurrences for p in patterns)
        avg_occurrences = total_occurrences / len(patterns)
        
        # Find most reused patterns
        top_patterns = sorted(patterns, key=lambda p: p.occurrences, reverse=True)[:5]
        
        return {
            'total_patterns': len(patterns),
            'total_occurrences': total_occurrences,
            'avg_occurrences': avg_occurrences,
            'top_patterns': [
                {
                    'id': p.pattern_id,
                    'type': p.pattern_type,
                    'occurrences': p.occurrences,
                    'files': len(p.files_used),
                    'compression': p.compression_ratio
                }
                for p in top_patterns
            ]
        }
    
    def _calculate_efficiency(self, stats) -> Dict:
        """Calculate compression efficiency metrics"""
        
        original = stats['original_size']
        compressed = stats['compressed_size']
        with_manifest = stats['with_manifest_size']
        
        return {
            'space_saved': original - with_manifest,
            'space_saved_pct': (original - with_manifest) / original * 100,
            'bits_per_char': (compressed * 8) / original,
            'entropy_reduction': (1 - compressed / original) * 100,
            'manifest_overhead': (with_manifest - compressed) / compressed * 100,
            'effective_ratio': original / with_manifest
        }
    
    def display_dashboard(self):
        """Display the metrics dashboard"""
        
        if not self.metrics:
            print("No metrics available. Run analyze_codebase first.")
            return
        
        m = self.metrics
        
        # Input Summary
        print("\n📁 INPUT SUMMARY")
        print("-" * 40)
        print(f"Files: {m['input']['files']}")
        print(f"Total size: {m['input']['total_size']:,} chars")
        print(f"Avg file size: {m['input']['avg_file_size']:.0f} chars")
        
        # IR Analysis
        print("\n🔬 IR ANALYSIS")
        print("-" * 40)
        ir = m['ir_analysis']
        print(f"Total IR nodes: {ir['total_nodes']}")
        print(f"Languages: {ir['languages']}")
        print(f"Structures:")
        for struct_type, count in ir['structures'].items():
            print(f"  - {struct_type}: {count}")
        print(f"Global patterns detected: {ir['global_patterns']}")
        print(f"Pattern dictionary size: {ir['pattern_dict_size']}")
        
        # Compression Results
        print("\n🗜️ COMPRESSION RESULTS")
        print("-" * 40)
        c = m['compression']
        print(f"Original: {c['original_size']:,} chars")
        print(f"Compressed: {c['compressed_size']:,} chars")
        print(f"Manifest: {c['manifest_size']:,} chars")
        print(f"Total: {c['total_size']:,} chars")
        print(f"Compression ratio: {c['compression_ratio']:.2f}x")
        print(f"Pattern reuse rate: {c['pattern_reuse']:.2f}x")
        print(f"IR compression gain: {c['ir_compression_gain']:.1f}%")
        
        # Pattern Analysis
        if 'patterns' in m and m['patterns']:
            print("\n🔍 PATTERN ANALYSIS")
            print("-" * 40)
            p = m['patterns']
            print(f"Total patterns: {p['total_patterns']}")
            print(f"Total occurrences: {p['total_occurrences']}")
            print(f"Avg occurrences: {p['avg_occurrences']:.1f}")
            
            if p['top_patterns']:
                print("\nTop patterns by reuse:")
                for i, pattern in enumerate(p['top_patterns'], 1):
                    print(f"  {i}. {pattern['id']}")
                    print(f"     Type: {pattern['type']}")
                    print(f"     Uses: {pattern['occurrences']} times in {pattern['files']} files")
                    print(f"     Compression: {pattern['compression']:.2f}x")
        
        # Efficiency Metrics
        print("\n⚡ EFFICIENCY METRICS")
        print("-" * 40)
        e = m['efficiency']
        print(f"Space saved: {e['space_saved']:,} chars ({e['space_saved_pct']:.1f}%)")
        print(f"Bits per char: {e['bits_per_char']:.2f}")
        print(f"Entropy reduction: {e['entropy_reduction']:.1f}%")
        print(f"Manifest overhead: {e['manifest_overhead']:.1f}%")
        print(f"Effective ratio: {e['effective_ratio']:.2f}x")
        
        # Visual Compression Bar
        print("\n📊 COMPRESSION VISUALIZATION")
        print("-" * 40)
        self._draw_compression_bar(c['original_size'], c['compressed_size'], c['total_size'])
        
        # Success Indicators
        print("\n✅ SUCCESS INDICATORS")
        print("-" * 40)
        
        success_metrics = [
            ("Compression > 2x", c['compression_ratio'] > 2.0),
            ("Pattern reuse > 1.5x", c['pattern_reuse'] > 1.5),
            ("Space saved > 50%", e['space_saved_pct'] > 50),
            ("IR gain > 90%", c['ir_compression_gain'] > 90),
            ("Manifest overhead < 50%", e['manifest_overhead'] < 50)
        ]
        
        for metric, passed in success_metrics:
            status = "✅" if passed else "❌"
            print(f"  {status} {metric}")
        
        passed_count = sum(1 for _, p in success_metrics if p)
        total_count = len(success_metrics)
        success_rate = passed_count / total_count * 100
        
        print(f"\nOverall success rate: {success_rate:.0f}% ({passed_count}/{total_count})")
        
        # Final Assessment
        print("\n🎯 FINAL ASSESSMENT")
        print("-" * 40)
        
        if success_rate >= 80 and c['compression_ratio'] > 3.0:
            print("⭐ EXCELLENT: IR compression is highly effective!")
            print(f"   Achieved {c['compression_ratio']:.2f}x compression")
            print(f"   Saved {e['space_saved_pct']:.1f}% storage")
        elif success_rate >= 60 and c['compression_ratio'] > 2.0:
            print("✅ GOOD: IR compression is working well")
            print(f"   Achieved {c['compression_ratio']:.2f}x compression")
            print(f"   Room for improvement in pattern detection")
        else:
            print("⚠️ NEEDS IMPROVEMENT: IR compression below targets")
            print(f"   Current ratio: {c['compression_ratio']:.2f}x")
            print(f"   Consider improving pattern detection")
    
    def _draw_compression_bar(self, original: int, compressed: int, total: int):
        """Draw ASCII compression visualization"""
        
        bar_width = 50
        
        # Calculate bar segments
        compressed_width = int((compressed / original) * bar_width)
        total_width = int((total / original) * bar_width)
        
        # Original bar
        print(f"Original:    [{'█' * bar_width}] {original:,} chars")
        
        # Compressed bar
        bar = '█' * compressed_width + '░' * (bar_width - compressed_width)
        print(f"Compressed:  [{bar}] {compressed:,} chars")
        
        # With manifest bar
        bar = '█' * total_width + '░' * (bar_width - total_width)
        print(f"w/ Manifest: [{bar}] {total:,} chars")
    
    def export_metrics(self, filepath: str = "ir_metrics.json"):
        """Export metrics to JSON file"""
        
        if not self.metrics:
            print("No metrics to export")
            return
        
        with open(filepath, 'w') as f:
            json.dump(self.metrics, f, indent=2, default=str)
        
        print(f"\n📄 Metrics exported to {filepath}")


def main():
    """Run the IR metrics dashboard"""
    
    # Create test codebase
    codebase = create_complex_codebase()
    
    # Initialize dashboard
    dashboard = IRMetricsDashboard()
    
    # Analyze codebase
    metrics = dashboard.analyze_codebase(codebase)
    
    # Display dashboard
    dashboard.display_dashboard()
    
    # Export metrics
    dashboard.export_metrics()
    
    # Show key metric for integration
    print("\n" + "="*80)
    print("🔑 KEY METRICS FOR INTEGRATION:")
    print(f"   IR Compression Ratio: {metrics['compression']['compression_ratio']:.2f}x")
    print(f"   Pattern Reuse Rate: {metrics['compression']['pattern_reuse']:.2f}x")
    print(f"   Storage Saved: {metrics['efficiency']['space_saved_pct']:.1f}%")
    print(f"   IR Nodes: {metrics['ir_analysis']['total_nodes']}")
    print(f"   Global Patterns: {metrics['ir_analysis']['global_patterns']}")


if __name__ == "__main__":
    main()