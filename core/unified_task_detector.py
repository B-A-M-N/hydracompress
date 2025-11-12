#!/usr/bin/env python3
"""
Unified Task Detector for HydraCompress
Single source of truth for detecting task types from user queries
"""

from enum import Enum
from typing import Dict, Tuple, Optional
from dataclasses import dataclass


class TaskType(Enum):
    """All supported task types"""
    GENERATE = "generate"
    DEBUG = "debug"
    TROUBLESHOOT = "troubleshoot"
    EXPLAIN = "explain"
    ANALYZE = "analyze"
    REFACTOR = "refactor"
    OPTIMIZE = "optimize"
    TEST = "test"
    DOCUMENT = "document"


@dataclass
class TaskConfig:
    """Configuration for a task type"""
    preservation_ratio: float  # How much code to preserve (0.0-1.0)
    critical_ratio: float      # Preservation for critical files
    supporting_ratio: float    # Preservation for supporting files
    reference_ratio: float     # Preservation for reference files
    max_compression: float     # Maximum compression ratio allowed
    min_chars_per_file: int   # Minimum characters to preserve per file
    focus: str                # What to focus on preserving
    keywords: list            # Keywords that trigger this task type
    scaling_factor: float = 1.0  # Dynamic scaling factor for 37% base


class UnifiedTaskDetector:
    """
    Unified task detection and configuration
    Single source of truth for all task types
    """
    
    def __init__(self):
        self.task_configs = self._initialize_task_configs()
        
    def _initialize_task_configs(self) -> Dict[TaskType, TaskConfig]:
        """Initialize configuration for all task types"""
        return {
            TaskType.GENERATE: TaskConfig(
                preservation_ratio=0.37,  # 37% base (100% scale)
                critical_ratio=0.42,
                supporting_ratio=0.37,
                reference_ratio=0.25,
                max_compression=3.0,
                min_chars_per_file=500,
                focus="complete implementations and logic",
                keywords=['generate', 'create', 'build', 'make', 'develop', 
                         'implement', 'monoscript', 'combine', 'merge', 'write', 
                         'add', 'new', 'scaffold', 'construct'],
                scaling_factor=1.0  # 100% of base (37%)
            ),
            
            TaskType.DEBUG: TaskConfig(
                preservation_ratio=0.37,  # 37% base (100% scale)
                critical_ratio=0.42,
                supporting_ratio=0.37,
                reference_ratio=0.20,
                max_compression=3.3,
                min_chars_per_file=400,
                focus="error handling, validation, and control flow",
                keywords=['debug', 'bug', 'fix', 'broken', 'not working', 
                         'issue', 'problem', 'error', 'exception', 'crash',
                         'fault', 'defect', 'glitch'],
                scaling_factor=1.0  # 100% of base (37%)
            ),
            
            TaskType.TROUBLESHOOT: TaskConfig(
                preservation_ratio=0.37 * 0.95,  # 95% scale = 35%
                critical_ratio=0.42 * 0.95,
                supporting_ratio=0.37 * 0.95,
                reference_ratio=0.20,
                max_compression=4.0,
                min_chars_per_file=350,
                focus="configuration, system interactions, and diagnostics",
                keywords=['troubleshoot', 'diagnose', 'investigate', 'why', 
                         "what's wrong", 'trace', 'root cause', 'performance',
                         'slow', 'memory', 'leak', 'bottleneck', 'profile'],
                scaling_factor=0.95  # 95% of base
            ),
            
            TaskType.EXPLAIN: TaskConfig(
                preservation_ratio=0.37 * 0.75,  # 75% scale = 28%
                critical_ratio=0.42 * 0.75,
                supporting_ratio=0.37 * 0.68,
                reference_ratio=0.15,
                max_compression=5.0,
                min_chars_per_file=300,
                focus="documentation, structure, and high-level logic",
                keywords=['explain', 'describe', 'how does', 'what does',
                         'understand', 'clarify', 'documentation', 'comment',
                         'walkthrough', 'tutorial', 'guide', 'teach'],
                scaling_factor=0.75  # 75% of base
            ),
            
            TaskType.ANALYZE: TaskConfig(
                preservation_ratio=0.37 * 0.68,  # 68% scale = 25%
                critical_ratio=0.42 * 0.68,
                supporting_ratio=0.37 * 0.54,
                reference_ratio=0.10,
                max_compression=8.0,
                min_chars_per_file=250,
                focus="patterns, relationships, and architecture",
                keywords=['analyze', 'review', 'assess', 'evaluate', 'check',
                         'audit', 'quality', 'structure', 'architecture',
                         'inspect', 'examine', 'study', 'survey'],
                scaling_factor=0.68  # 68% of base
            ),
            
            TaskType.REFACTOR: TaskConfig(
                preservation_ratio=0.37 * 0.95,  # 95% scale = 35%
                critical_ratio=0.42 * 0.95,
                supporting_ratio=0.37 * 0.95,
                reference_ratio=0.20,
                max_compression=4.0,
                min_chars_per_file=400,
                focus="code structure, patterns, and dependencies",
                keywords=['refactor', 'restructure', 'reorganize', 'cleanup',
                         'improve', 'modernize', 'simplify', 'extract',
                         'inline', 'rename', 'move', 'split'],
                scaling_factor=0.95  # 95% of base
            ),
            
            TaskType.OPTIMIZE: TaskConfig(
                preservation_ratio=0.37 * 0.80,  # 80% scale = 30%
                critical_ratio=0.42 * 0.80,
                supporting_ratio=0.37 * 0.80,
                reference_ratio=0.15,
                max_compression=5.0,
                min_chars_per_file=350,
                focus="performance hotspots, algorithms, and bottlenecks",
                keywords=['optimize', 'speed up', 'faster', 'improve performance',
                         'reduce memory', 'efficiency', 'acceleration', 'tune',
                         'enhance', 'boost', 'streamline'],
                scaling_factor=0.80  # 80% of base
            ),
            
            TaskType.TEST: TaskConfig(
                preservation_ratio=0.37 * 0.90,  # 90% scale = 33%
                critical_ratio=0.42 * 0.90,
                supporting_ratio=0.37 * 0.90,
                reference_ratio=0.20,
                max_compression=4.0,
                min_chars_per_file=400,
                focus="test cases, assertions, and coverage",
                keywords=['test', 'unit test', 'integration test', 'verify',
                         'validate', 'assert', 'coverage', 'mock', 'stub',
                         'fixture', 'pytest', 'unittest', 'check'],
                scaling_factor=0.90  # 90% of base
            ),
            
            TaskType.DOCUMENT: TaskConfig(
                preservation_ratio=0.37 * 0.60,  # 60% scale = 22%
                critical_ratio=0.42 * 0.60,
                supporting_ratio=0.37 * 0.50,
                reference_ratio=0.10,
                max_compression=8.0,
                min_chars_per_file=200,
                focus="signatures, docstrings, and API surface",
                keywords=['document', 'docs', 'api', 'readme', 'docstring',
                         'annotate', 'specification', 'manual', 'reference',
                         'javadoc', 'sphinx', 'markdown'],
                scaling_factor=0.60  # 60% of base
            )
        }
    
    def detect_task_type(self, query: str) -> Tuple[TaskType, TaskConfig]:
        """
        Detect task type from user query
        
        Returns:
            Tuple of (TaskType, TaskConfig)
        """
        query_lower = query.lower()
        
        # Check each task type's keywords
        # Order matters - more specific tasks first
        for task_type, config in self.task_configs.items():
            for keyword in config.keywords:
                if keyword in query_lower:
                    return task_type, config
        
        # Default to analyze if no match
        return TaskType.ANALYZE, self.task_configs[TaskType.ANALYZE]
    
    def get_task_config(self, task_type: TaskType) -> TaskConfig:
        """Get configuration for a specific task type"""
        return self.task_configs.get(task_type, self.task_configs[TaskType.ANALYZE])
    
    def get_preservation_ratio(self, query: str) -> float:
        """Get preservation ratio for a query"""
        _, config = self.detect_task_type(query)
        return config.preservation_ratio
    
    def get_dynamic_preservation_ratio(self, query: str, base_ratio: float = 0.37) -> float:
        """
        Dynamically adjust preservation ratio based on query complexity
        Base is 37% - the optimal sweet spot
        """
        task_type, config = self.detect_task_type(query)
        
        # Apply task-specific scaling to the 37% base
        dynamic_ratio = base_ratio * config.scaling_factor
        
        # Adjust for query complexity indicators
        query_lower = query.lower()
        
        # Complex queries need slightly more preservation
        if any(word in query_lower for word in ['complex', 'entire', 'all', 'complete', 'full']):
            dynamic_ratio *= 1.05  # +5% for complex requests
        
        # Specific/targeted queries can use slightly less
        if any(word in query_lower for word in ['specific', 'single', 'only', 'just', 'simple']):
            dynamic_ratio *= 0.95  # -5% for targeted requests
        
        # Ensure we stay within reasonable bounds
        return max(0.20, min(0.45, dynamic_ratio))
    
    def get_compression_config(self, query: str) -> Dict:
        """Get full compression configuration for a query"""
        task_type, config = self.detect_task_type(query)
        
        # Get dynamic preservation ratio
        dynamic_ratio = self.get_dynamic_preservation_ratio(query)
        
        return {
            'task_type': task_type.value,
            'preservation_ratio': config.preservation_ratio,
            'critical_ratio': config.critical_ratio,
            'supporting_ratio': config.supporting_ratio,
            'reference_ratio': config.reference_ratio,
            'max_compression': config.max_compression,
            'min_chars_per_file': config.min_chars_per_file,
            'focus': config.focus
        }
    
    def format_task_summary(self) -> str:
        """Format a summary of all supported task types"""
        lines = ["Supported Task Types:"]
        lines.append("-" * 60)
        
        for task_type, config in self.task_configs.items():
            lines.append(f"\n{task_type.value.upper()}:")
            lines.append(f"  Preservation: {int(config.preservation_ratio * 100)}%")
            lines.append(f"  Max Compression: {config.max_compression:.1f}x")
            lines.append(f"  Focus: {config.focus}")
            lines.append(f"  Keywords: {', '.join(config.keywords[:5])}...")
        
        return '\n'.join(lines)


# Global instance for easy access
_detector = None

def get_task_detector() -> UnifiedTaskDetector:
    """Get the global task detector instance"""
    global _detector
    if _detector is None:
        _detector = UnifiedTaskDetector()
    return _detector


def detect_task_type(query: str) -> Tuple[str, float]:
    """
    Convenience function to detect task type and get preservation ratio
    
    Returns:
        Tuple of (task_type_string, preservation_ratio)
    """
    detector = get_task_detector()
    task_type, config = detector.detect_task_type(query)
    return task_type.value, config.preservation_ratio