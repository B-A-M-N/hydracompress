#!/usr/bin/env python3
"""
Monitor compression quality and ensure safety limits are working
Track that we're preserving content, not destroying it
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress
import json
from datetime import datetime

class CompressionQualityMonitor:
    """Monitor compression to ensure content preservation"""
    
    def __init__(self):
        self.results = []
        self.alert_threshold = {
            'max_compression': 5.0,  # Alert if exceeds 5x
            'min_retention': 0.5,    # Alert if less than 50% retained
            'min_syntactic': 0.5,    # Alert if syntactic fidelity below 50%
        }
        
    def analyze_compression(self, filename: str, original: str, result: dict) -> dict:
        """Analyze compression quality"""
        
        analysis = {
            'filename': filename,
            'timestamp': datetime.now().isoformat(),
            'original_size': len(original),
            'compressed_size': result.get('compressed_size', len(original)),
            'compression_ratio': result.get('compression_ratio', 1.0),
            'content_retention': result.get('compressed_size', len(original)) / len(original),
            'syntactic_fidelity': result.get('fidelity', {}).get('syntactic', 0),
            'semantic_fidelity': result.get('fidelity', {}).get('semantic', 0),
            'alerts': []
        }
        
        # Check for issues
        if analysis['compression_ratio'] > self.alert_threshold['max_compression']:
            analysis['alerts'].append(f"⚠️ HIGH COMPRESSION: {analysis['compression_ratio']:.1f}x exceeds {self.alert_threshold['max_compression']}x limit")
            
        if analysis['content_retention'] < self.alert_threshold['min_retention']:
            analysis['alerts'].append(f"⚠️ LOW RETENTION: Only {analysis['content_retention']:.1%} content retained")
            
        if analysis['syntactic_fidelity'] < self.alert_threshold['min_syntactic']:
            analysis['alerts'].append(f"⚠️ LOW FIDELITY: Syntactic fidelity {analysis['syntactic_fidelity']:.1%} below threshold")
            
        # Check for pattern references
        compressed = result.get('compressed', '')[:500]
        if '@p' in compressed or '@pattern' in compressed:
            pattern_count = compressed.count('@p') + compressed.count('@pattern')
            analysis['alerts'].append(f"⚠️ PATTERNS: Found {pattern_count} pattern references in first 500 chars")
            
        self.results.append(analysis)
        return analysis
    
    def print_report(self):
        """Print quality report"""
        
        print("\n" + "=" * 80)
        print("📊 COMPRESSION QUALITY REPORT")
        print("=" * 80)
        
        if not self.results:
            print("No compression results to analyze")
            return
            
        # Summary statistics
        avg_ratio = sum(r['compression_ratio'] for r in self.results) / len(self.results)
        avg_retention = sum(r['content_retention'] for r in self.results) / len(self.results)
        avg_syntactic = sum(r['syntactic_fidelity'] for r in self.results) / len(self.results)
        
        print(f"\n📈 OVERALL STATISTICS ({len(self.results)} files):")
        print(f"  • Average Compression: {avg_ratio:.2f}x")
        print(f"  • Average Retention: {avg_retention:.1%}")
        print(f"  • Average Syntactic Fidelity: {avg_syntactic:.1%}")
        
        # Safety assessment
        print(f"\n🛡️ SAFETY ASSESSMENT:")
        if avg_ratio <= 2.0:
            print(f"  ✅ Compression is SAFE ({avg_ratio:.2f}x ≤ 2.0x)")
        elif avg_ratio <= 5.0:
            print(f"  ⚠️ Compression is MODERATE ({avg_ratio:.2f}x)")
        else:
            print(f"  ❌ Compression is AGGRESSIVE ({avg_ratio:.2f}x > 5.0x)")
            
        if avg_retention >= 0.5:
            print(f"  ✅ Content retention is GOOD ({avg_retention:.1%} ≥ 50%)")
        else:
            print(f"  ❌ Content retention is LOW ({avg_retention:.1%} < 50%)")
            
        # Individual file results
        print(f"\n📁 FILE-BY-FILE RESULTS:")
        print("-" * 80)
        
        for result in self.results:
            status = "✅" if not result['alerts'] else "⚠️"
            print(f"\n{status} {result['filename']}")
            print(f"  Compression: {result['compression_ratio']:.2f}x")
            print(f"  Retention: {result['content_retention']:.1%}")
            print(f"  Syntactic: {result['syntactic_fidelity']:.1%}")
            
            if result['alerts']:
                for alert in result['alerts']:
                    print(f"  {alert}")
                    
        # Alerts summary
        all_alerts = [alert for r in self.results for alert in r['alerts']]
        if all_alerts:
            print(f"\n⚠️ TOTAL ALERTS: {len(all_alerts)}")
            unique_types = set(alert.split(':')[0] for alert in all_alerts)
            for alert_type in unique_types:
                count = sum(1 for a in all_alerts if a.startswith(alert_type))
                print(f"  • {alert_type}: {count} occurrences")
        else:
            print(f"\n✅ NO ALERTS - All compressions within safe limits")
            
        print("\n" + "=" * 80)
        
    def save_report(self, filename: str = "compression_quality_report.json"):
        """Save report to file"""
        with open(filename, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'results': self.results,
                'summary': {
                    'files_analyzed': len(self.results),
                    'avg_compression': sum(r['compression_ratio'] for r in self.results) / len(self.results) if self.results else 0,
                    'avg_retention': sum(r['content_retention'] for r in self.results) / len(self.results) if self.results else 0,
                    'total_alerts': sum(len(r['alerts']) for r in self.results)
                }
            }, f, indent=2)
        print(f"Report saved to {filename}")


def test_compression_quality():
    """Test compression quality on various files"""
    
    monitor = CompressionQualityMonitor()
    hydra = HydraCompress(enable_integrated_features=False)  # Use safe mode
    
    # Test files
    test_files = [
        ("simple.py", "def hello():\n    print('Hello')\n" * 10),
        ("complex.py", """
class ComplexClass:
    def __init__(self):
        self.data = []
        
    def process(self, item):
        # Complex processing
        result = item * 2
        self.data.append(result)
        return result
""" * 5),
        ("repetitive.py", "x = 1\n" * 100),
    ]
    
    print("Testing compression quality on sample files...")
    
    for filename, content in test_files:
        print(f"\nCompressing {filename}...")
        result = hydra.compress(content, filename=filename)
        analysis = monitor.analyze_compression(filename, content, result)
        
    monitor.print_report()
    monitor.save_report()


if __name__ == "__main__":
    test_compression_quality()