#!/usr/bin/env python3
"""
Optimized Compression Engine for HydraCompress
Implements dynamic allocation, intelligent prioritization, and adaptive compression
"""

import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import re


@dataclass
class OptimizedConfig:
    """Optimized configuration for compression"""
    # Token limits
    max_tokens: int = 31500
    chars_per_token: float = 4.5  # More accurate ratio
    
    # Minimum viable content sizes
    min_critical_size: int = 1500
    min_supporting_size: int = 1000
    min_reference_size: int = 400
    
    # Quality thresholds
    min_code_preservation: float = 0.35  # Minimum 35% real code
    max_pattern_ratio: float = 0.65  # Maximum 65% patterns
    
    # Compression limits - PRESERVE 20% minimum
    max_compression_ratio: float = 5.0  # Maximum 5x compression (preserve 20%)
    optimal_compression_ratio: float = 3.0  # Optimal 3x (preserve 33%)
    
    # File distribution targets
    ideal_critical_count: int = 20
    ideal_supporting_count: int = 30
    max_total_files: int = 100


class OptimizedCompressionEngine:
    """
    Optimized compression engine with dynamic allocation and intelligent prioritization
    """
    
    def __init__(self, config: Optional[OptimizedConfig] = None):
        self.config = config or OptimizedConfig()
        self.char_budget = int(self.config.max_tokens * self.config.chars_per_token)
    
    def calculate_dynamic_budget(self, file_counts: Dict[str, int], 
                                task_type: str = 'generate') -> Dict[str, Dict]:
        """
        Calculate optimal budget allocation based on actual file counts
        
        Returns detailed budget with per-file allocations
        """
        critical_count = file_counts.get('critical', 0)
        supporting_count = file_counts.get('supporting', 0)
        reference_count = file_counts.get('reference', 0)
        total_count = critical_count + supporting_count + reference_count
        
        if total_count == 0:
            return {}
        
        # Calculate optimal distribution based on task type
        if task_type in ['generate', 'create', 'build']:
            # For generation, prioritize actual code preservation
            budget_distribution = self._optimize_for_generation(
                critical_count, supporting_count, reference_count
            )
        elif task_type in ['debug', 'troubleshoot']:
            # For debugging, maximize context
            budget_distribution = self._optimize_for_debugging(
                critical_count, supporting_count, reference_count
            )
        else:
            # Default balanced distribution
            budget_distribution = self._balanced_allocation(
                critical_count, supporting_count, reference_count
            )
        
        return budget_distribution
    
    def _optimize_for_generation(self, critical: int, supporting: int, 
                                reference: int) -> Dict[str, Dict]:
        """
        Optimize budget for code generation tasks
        """
        total_files = critical + supporting + reference
        
        # Dynamic allocation based on file counts
        if total_files <= 30:
            # Few files - generous allocation
            return self._generous_allocation(critical, supporting, reference)
        elif total_files <= 60:
            # Medium count - balanced allocation
            return self._balanced_allocation(critical, supporting, reference)
        else:
            # Many files - efficient allocation
            return self._efficient_allocation(critical, supporting, reference)
    
    def _generous_allocation(self, critical: int, supporting: int, 
                            reference: int) -> Dict[str, Dict]:
        """
        Generous allocation for small file counts
        """
        # Ensure minimum sizes
        critical_size = max(2500, self.char_budget // (critical * 2)) if critical else 0
        supporting_size = max(1800, self.char_budget // (supporting * 3)) if supporting else 0
        reference_size = max(800, self.char_budget // (reference * 5)) if reference else 0
        
        # Adjust if over budget
        total_needed = (critical * critical_size + 
                       supporting * supporting_size + 
                       reference * reference_size)
        
        if total_needed > self.char_budget:
            scale_factor = self.char_budget / total_needed
            critical_size = int(critical_size * scale_factor)
            supporting_size = int(supporting_size * scale_factor)
            reference_size = int(reference_size * scale_factor)
        
        return {
            'critical': {
                'total': critical * critical_size,
                'per_file': critical_size,
                'count': critical,
                'compression': 'light'
            },
            'supporting': {
                'total': supporting * supporting_size,
                'per_file': supporting_size,
                'count': supporting,
                'compression': 'moderate'
            },
            'reference': {
                'total': reference * reference_size,
                'per_file': reference_size,
                'count': reference,
                'compression': 'heavy'
            }
        }
    
    def _balanced_allocation(self, critical: int, supporting: int, 
                           reference: int) -> Dict[str, Dict]:
        """
        Balanced allocation for medium file counts
        """
        # Calculate proportional allocation
        total_files = critical + supporting + reference
        
        # Weight factors for importance
        critical_weight = 2.5
        supporting_weight = 1.5
        reference_weight = 0.5
        
        total_weight = (critical * critical_weight + 
                       supporting * supporting_weight + 
                       reference * reference_weight)
        
        if total_weight == 0:
            return {}
        
        # Allocate budget proportionally
        critical_budget = int(self.char_budget * (critical * critical_weight / total_weight))
        supporting_budget = int(self.char_budget * (supporting * supporting_weight / total_weight))
        reference_budget = int(self.char_budget * (reference * reference_weight / total_weight))
        
        # Calculate per-file sizes with minimums
        critical_size = max(self.config.min_critical_size, 
                          critical_budget // critical) if critical else 0
        supporting_size = max(self.config.min_supporting_size,
                            supporting_budget // supporting) if supporting else 0
        reference_size = max(self.config.min_reference_size,
                           reference_budget // reference) if reference else 0
        
        return {
            'critical': {
                'total': critical * critical_size,
                'per_file': critical_size,
                'count': critical,
                'compression': 'light'
            },
            'supporting': {
                'total': supporting * supporting_size,
                'per_file': supporting_size,
                'count': supporting,
                'compression': 'moderate'
            },
            'reference': {
                'total': reference * reference_size,
                'per_file': reference_size,
                'count': reference,
                'compression': 'heavy'
            }
        }
    
    def _efficient_allocation(self, critical: int, supporting: int, 
                             reference: int) -> Dict[str, Dict]:
        """
        Efficient allocation for large file counts - PRESERVE 20% minimum
        """
        # For many files, use smart prioritization
        total_files = critical + supporting + reference
        
        # DON'T limit files - include all with graduated compression
        # if total_files > self.config.max_total_files:
        #     scale = self.config.max_total_files / total_files
        #     critical = int(critical * scale)
        #     supporting = int(supporting * scale)  
        #     reference = int(reference * scale)
        
        # Allocate budget to preserve at least 20% overall
        # With many files, give more budget to critical files
        critical_size = max(3000, self.char_budget * 0.5 / max(1, critical))  # Increased minimum
        supporting_size = max(2000, self.char_budget * 0.35 / max(1, supporting))  # Increased minimum
        reference_size = max(1000, self.char_budget * 0.15 / max(1, reference))  # Increased minimum
        
        return {
            'critical': {
                'total': int(critical * critical_size),
                'per_file': int(critical_size),
                'count': critical,
                'compression': 'moderate'  # More compression for many files
            },
            'supporting': {
                'total': int(supporting * supporting_size),
                'per_file': int(supporting_size),
                'count': supporting,
                'compression': 'heavy'
            },
            'reference': {
                'total': int(reference * reference_size),
                'per_file': int(reference_size),
                'count': reference,
                'compression': 'ultra'
            }
        }
    
    def _optimize_for_debugging(self, critical: int, supporting: int, 
                               reference: int) -> Dict[str, Dict]:
        """
        Optimize for debugging - maximize context and detail
        """
        # For debugging, preserve as much as possible
        total_files = critical + supporting + reference
        
        # Equal distribution for debugging
        per_file_budget = self.char_budget // max(1, total_files)
        
        # Ensure good minimums for debugging
        critical_size = max(2000, per_file_budget)
        supporting_size = max(1500, per_file_budget)
        reference_size = max(1000, per_file_budget)
        
        return {
            'critical': {
                'total': critical * critical_size,
                'per_file': critical_size,
                'count': critical,
                'compression': 'minimal'
            },
            'supporting': {
                'total': supporting * supporting_size,
                'per_file': supporting_size,
                'count': supporting,
                'compression': 'light'
            },
            'reference': {
                'total': reference * reference_size,
                'per_file': reference_size,
                'count': reference,
                'compression': 'moderate'
            }
        }
    
    def calculate_compression_ratio(self, original_size: int, 
                                   target_size: int, 
                                   compression_level: str) -> float:
        """
        Calculate optimal compression ratio based on content and level
        """
        natural_ratio = original_size / max(1, target_size)
        
        # Apply compression level limits - PRESERVE 20% minimum
        level_limits = {
            'minimal': 1.5,   # Preserve 67%
            'light': 3.0,     # Preserve 33%
            'moderate': 5.0,  # Preserve 20%
            'heavy': 8.0,     # Preserve 12.5%
            'ultra': 10.0     # Preserve 10%
        }
        
        max_ratio = level_limits.get(compression_level, 5.0)
        
        # Ensure we don't over-compress
        return min(natural_ratio, max_ratio, self.config.max_compression_ratio)
    
    def validate_compression_quality(self, compressed_content: str, 
                                    original_content: str,
                                    compression_level: str) -> Dict[str, any]:
        """
        Validate that compression preserves sufficient code quality
        """
        # Count actual code vs patterns
        pattern_count = len(re.findall(r'@[A-Z]+\d+', compressed_content))
        
        # Count code constructs
        code_constructs = {
            'functions': len(re.findall(r'def \w+', compressed_content)),
            'classes': len(re.findall(r'class \w+', compressed_content)),
            'imports': len(re.findall(r'^import |^from ', compressed_content, re.MULTILINE)),
            'returns': len(re.findall(r'return ', compressed_content)),
        }
        
        # Calculate preservation ratio
        compressed_lines = compressed_content.count('\n')
        original_lines = original_content.count('\n')
        preservation_ratio = compressed_lines / max(1, original_lines)
        
        # Determine quality
        if compression_level in ['minimal', 'light']:
            min_preservation = 0.5
        elif compression_level == 'moderate':
            min_preservation = 0.3
        else:
            min_preservation = 0.15
        
        is_acceptable = (
            preservation_ratio >= min_preservation and
            sum(code_constructs.values()) > 0
        )
        
        return {
            'acceptable': is_acceptable,
            'preservation_ratio': preservation_ratio,
            'pattern_count': pattern_count,
            'code_constructs': code_constructs,
            'recommendation': 'adjust' if not is_acceptable else 'ok'
        }


class IntelligentFilePrioritizer:
    """
    Intelligently prioritize files based on content and relationships
    """
    
    def prioritize_files(self, files: Dict[str, str], 
                        query: str = "",
                        task_type: str = "generate") -> Dict[str, List[str]]:
        """
        Categorize and prioritize files intelligently
        
        Returns:
            Dict with 'critical', 'supporting', 'reference' file lists
        """
        file_scores = {}
        
        for filename, content in files.items():
            score = self._calculate_file_score(filename, content, query, task_type)
            file_scores[filename] = score
        
        # Sort by score
        sorted_files = sorted(file_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Categorize based on scores and task
        if task_type in ['generate', 'create', 'build']:
            return self._categorize_for_generation(sorted_files, len(files))
        elif task_type in ['debug', 'troubleshoot']:
            return self._categorize_for_debugging(sorted_files, len(files))
        else:
            return self._balanced_categorization(sorted_files, len(files))
    
    def _calculate_file_score(self, filename: str, content: str, 
                             query: str, task_type: str) -> float:
        """
        Calculate importance score for a file
        """
        score = 0.0
        
        # File type scoring
        if filename.endswith(('main.py', '__init__.py', 'app.py')):
            score += 10.0
        elif filename.endswith('.py'):
            score += 5.0
        
        # Content analysis
        lines = content.split('\n')
        
        # Implementation density
        code_lines = [l for l in lines if l.strip() and not l.strip().startswith('#')]
        score += len(code_lines) / 100  # Normalize by 100 lines
        
        # Class and function definitions
        score += len(re.findall(r'^class \w+', content, re.MULTILINE)) * 3
        score += len(re.findall(r'^def \w+', content, re.MULTILINE)) * 1.5
        score += len(re.findall(r'^async def \w+', content, re.MULTILINE)) * 2
        
        # Imports (indicates dependencies)
        import_count = len(re.findall(r'^import |^from ', content, re.MULTILINE))
        score += min(import_count * 0.5, 5)  # Cap at 5 points
        
        # Query relevance
        if query:
            query_terms = query.lower().split()
            content_lower = content.lower()
            for term in query_terms:
                if term in content_lower:
                    score += 2.0
                if term in filename.lower():
                    score += 3.0
        
        # Task-specific adjustments
        if task_type in ['generate', 'create']:
            # Prioritize implementation files
            if 'test' in filename.lower():
                score *= 0.5  # Deprioritize tests
            if 'example' in filename.lower() or 'doc' in filename.lower():
                score *= 0.3  # Deprioritize examples/docs
        
        return score
    
    def _categorize_for_generation(self, sorted_files: List[Tuple[str, float]], 
                                  total_count: int) -> Dict[str, List[str]]:
        """
        Categorize ALL files for generation tasks - NO EXCLUSIONS
        """
        # CRITICAL: Include ALL files, just categorize them
        # Adaptive thresholds based on total file count
        if total_count <= 20:
            critical_pct = 0.8
            supporting_pct = 0.2
        elif total_count <= 50:
            critical_pct = 0.4
            supporting_pct = 0.4
        elif total_count <= 100:
            critical_pct = 0.25
            supporting_pct = 0.45
        else:
            # For very large codebases
            critical_pct = 0.15  # Top 15% are critical
            supporting_pct = 0.35 # Next 35% are supporting
            # Remaining 50% are reference
        
        critical_count = max(1, int(total_count * critical_pct))
        supporting_count = max(0, int(total_count * supporting_pct))
        
        # ENSURE ALL FILES ARE INCLUDED
        critical = [f[0] for f in sorted_files[:critical_count]]
        supporting = [f[0] for f in sorted_files[critical_count:critical_count + supporting_count]]
        reference = [f[0] for f in sorted_files[critical_count + supporting_count:]]
        
        # Verify all files are categorized
        total_categorized = len(critical) + len(supporting) + len(reference)
        assert total_categorized == total_count, f"Lost files! {total_categorized} != {total_count}"
        
        return {
            'critical': critical,
            'supporting': supporting,
            'reference': reference
        }
    
    def _categorize_for_debugging(self, sorted_files: List[Tuple[str, float]], 
                                 total_count: int) -> Dict[str, List[str]]:
        """
        For debugging, include more files as critical
        """
        # More generous critical allocation for debugging
        critical_count = min(40, int(total_count * 0.6))
        supporting_count = min(30, int(total_count * 0.3))
        
        critical = [f[0] for f in sorted_files[:critical_count]]
        supporting = [f[0] for f in sorted_files[critical_count:critical_count + supporting_count]]
        reference = [f[0] for f in sorted_files[critical_count + supporting_count:]]
        
        return {
            'critical': critical,
            'supporting': supporting,
            'reference': reference
        }
    
    def _balanced_categorization(self, sorted_files: List[Tuple[str, float]], 
                                total_count: int) -> Dict[str, List[str]]:
        """
        Balanced categorization for general tasks
        """
        critical_count = max(1, min(25, int(total_count * 0.35)))
        supporting_count = max(0, min(35, int(total_count * 0.45)))
        
        critical = [f[0] for f in sorted_files[:critical_count]]
        supporting = [f[0] for f in sorted_files[critical_count:critical_count + supporting_count]]
        reference = [f[0] for f in sorted_files[critical_count + supporting_count:]]
        
        return {
            'critical': critical,
            'supporting': supporting,
            'reference': reference
        }