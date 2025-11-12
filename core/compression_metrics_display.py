import re
#!/usr/bin/env python3
"""
Compression metrics display for backend - shows character and token counts
Makes compression rates visible in real-time
"""

import sys
from typing import Dict, Any, Optional
from datetime import datetime
from colorama import init, Fore, Style, Back
import json

# Initialize colorama for colored output
init(autoreset=True)

class CompressionMetricsDisplay:
    """Display compression metrics prominently in backend"""
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.metrics_history = []
        
    def display_metrics(self, result: Dict[str, Any], filename: str = "unknown"):
        """Display compression metrics prominently"""
        
        # Extract metrics
        original_size = result.get('original_size', 0)
        compressed_size = result.get('compressed_size', 0)
        ratio = result.get('compression_ratio', 1.0)
        
        # Calculate percentages
        reduction = (1 - 1/ratio) * 100 if ratio > 1 else 0
        retained = (compressed_size / original_size * 100) if original_size > 0 else 100
        
        # Token counts (if available)
        original_tokens = result.get('original_tokens', 0)
        compressed_tokens = result.get('compressed_tokens', 0)
        token_ratio = original_tokens / compressed_tokens if compressed_tokens > 0 else 1.0
        
        # Create visual bar
        bar_length = 40
        filled_length = int(bar_length * (compressed_size / original_size)) if original_size > 0 else bar_length
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        
        # Print header
        print("\n" + "="*80)
        print(f"{Fore.CYAN}{Style.BRIGHT}📊 COMPRESSION METRICS - {filename}{Style.RESET_ALL}")
        print("="*80)
        
        # Character metrics
        print(f"\n{Fore.YELLOW}📝 CHARACTER COMPRESSION:{Style.RESET_ALL}")
        print(f"  Original:    {Fore.RED}{original_size:>10,}{Style.RESET_ALL} chars")
        print(f"  Compressed:  {Fore.GREEN}{compressed_size:>10,}{Style.RESET_ALL} chars")
        print(f"  Ratio:       {Fore.CYAN}{ratio:>10.2f}x{Style.RESET_ALL}")
        print(f"  Reduction:   {Fore.MAGENTA}{reduction:>10.1f}%{Style.RESET_ALL}")
        print(f"  Retained:    {Fore.BLUE}{retained:>10.1f}%{Style.RESET_ALL}")
        
        # Visual representation
        print(f"\n  {Fore.WHITE}[{bar}] {retained:.1f}% content retained{Style.RESET_ALL}")
        
        # Token metrics (if available)
        if original_tokens > 0:
            print(f"\n{Fore.YELLOW}🔤 TOKEN COMPRESSION:{Style.RESET_ALL}")
            print(f"  Original:    {Fore.RED}{original_tokens:>10,}{Style.RESET_ALL} tokens")
            print(f"  Compressed:  {Fore.GREEN}{compressed_tokens:>10,}{Style.RESET_ALL} tokens")
            print(f"  Ratio:       {Fore.CYAN}{token_ratio:>10.2f}x{Style.RESET_ALL}")
            
        # Fidelity scores (if available)
        if 'fidelity' in result:
            fidelity = result['fidelity']
            print(f"\n{Fore.YELLOW}🎯 FIDELITY SCORES:{Style.RESET_ALL}")
            
            syntactic = fidelity.get('syntactic', 0) * 100
            semantic = fidelity.get('semantic', 0) * 100
            functional = fidelity.get('functional', 0) * 100
            
            # Color code based on threshold
            syn_color = Fore.GREEN if syntactic >= 75 else Fore.YELLOW if syntactic >= 50 else Fore.RED
            sem_color = Fore.GREEN if semantic >= 85 else Fore.YELLOW if semantic >= 70 else Fore.RED
            func_color = Fore.GREEN if functional >= 80 else Fore.YELLOW if functional >= 60 else Fore.RED
            
            print(f"  Syntactic:   {syn_color}{syntactic:>10.1f}%{Style.RESET_ALL} (target: 75%)")
            print(f"  Semantic:    {sem_color}{semantic:>10.1f}%{Style.RESET_ALL} (target: 85%)")
            print(f"  Functional:  {func_color}{functional:>10.1f}%{Style.RESET_ALL} (target: 80%)")
        
        # Safety status
        print(f"\n{Fore.YELLOW}🛡️ SAFETY STATUS:{Style.RESET_ALL}")
        if ratio <= 2.0 and retained >= 50:
            print(f"  {Fore.GREEN}✅ SAFE - Compression within limits{Style.RESET_ALL}")
        elif ratio <= 5.0 and retained >= 30:
            print(f"  {Fore.YELLOW}⚠️ MODERATE - Monitor compression{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ AGGRESSIVE - Content may be lost{Style.RESET_ALL}")
            
        # Stage breakdown (if available)
        if 'stage_ratios' in result:
            print(f"\n{Fore.YELLOW}📈 STAGE BREAKDOWN:{Style.RESET_ALL}")
            stages = result['stage_ratios']
            for stage, ratio in stages.items():
                if isinstance(ratio, (int, float)):
                    print(f"  {stage:20s} {Fore.CYAN}{ratio:.2f}x{Style.RESET_ALL}")
                    
        print("\n" + "="*80)
        
        # Store in history
        self.metrics_history.append({
            'timestamp': datetime.now().isoformat(),
            'filename': filename,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'ratio': ratio,
            'retained_percent': retained
        })
        
    def display_summary(self):
        """Display summary of all compressions"""
        
        if not self.metrics_history:
            return
            
        print("\n" + "="*80)
        print(f"{Fore.CYAN}{Style.BRIGHT}📊 COMPRESSION SUMMARY - {len(self.metrics_history)} files{Style.RESET_ALL}")
        print("="*80)
        
        # Calculate totals
        total_original = sum(m['original_size'] for m in self.metrics_history)
        total_compressed = sum(m['compressed_size'] for m in self.metrics_history)
        overall_ratio = total_original / total_compressed if total_compressed > 0 else 1.0
        
        print(f"\n{Fore.YELLOW}TOTALS:{Style.RESET_ALL}")
        print(f"  Total Original:    {Fore.RED}{total_original:>12,}{Style.RESET_ALL} chars")
        print(f"  Total Compressed:  {Fore.GREEN}{total_compressed:>12,}{Style.RESET_ALL} chars")
        print(f"  Overall Ratio:     {Fore.CYAN}{overall_ratio:>12.2f}x{Style.RESET_ALL}")
        print(f"  Space Saved:       {Fore.MAGENTA}{total_original - total_compressed:>12,}{Style.RESET_ALL} chars")
        
        # File list
        print(f"\n{Fore.YELLOW}FILES:{Style.RESET_ALL}")
        for m in self.metrics_history[-10:]:  # Last 10 files
            status = "✅" if m['ratio'] <= 2.0 else "⚠️" if m['ratio'] <= 5.0 else "❌"
            print(f"  {status} {m['filename']:30s} {m['ratio']:.2f}x ({m['retained_percent']:.0f}% retained)")
            
        print("\n" + "="*80)
        
    def save_metrics(self, filename: str = "compression_metrics.json"):
        """Save metrics to file"""
        with open(filename, 'w') as f:
            json.dump(self.metrics_history, f, indent=2)
        print(f"{Fore.GREEN}💾 Metrics saved to {filename}{Style.RESET_ALL}")


# Global instance
metrics_display = CompressionMetricsDisplay()

def show_compression_metrics(result: Dict[str, Any], filename: str = "unknown"):
    """Global function to display metrics"""
    metrics_display.display_metrics(result, filename)
    
def show_compression_summary():
    """Show summary of all compressions"""
    metrics_display.display_summary()