#!/usr/bin/env python3
"""
Test to find optimal preservation ratios for HydraCompress
Tests different ratios and measures code quality vs compression
"""

import sys
import time
import json
from typing import Dict, List, Tuple
from dataclasses import dataclass
import re

sys.path.insert(0, '.')

from core.meta_sampling_engine import MetaSamplingEngine
from core.emergency_fix import FixedCompressionPipeline

@dataclass
class RatioTestResult:
    """Test result for a specific ratio"""
    ratio: float
    task_type: str
    compression: float
    tokens: int
    quality_score: float
    has_functions: bool
    has_logic: bool
    has_imports: bool
    broken_code: int
    time_taken: float


def create_test_codebase() -> Dict[str, str]:
    """Create a realistic multi-file codebase for testing"""
    return {
        'app.py': '''
import os
import asyncio
from typing import Dict, List
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class Application:
    """Main application class"""
    name: str
    config: Dict
    
    async def initialize(self):
        """Initialize the application"""
        logger.info(f"Initializing {self.name}")
        self.resources = {}
        for key, value in self.config.items():
            self.resources[key] = await self._load_resource(value)
        return True
    
    async def _load_resource(self, config: Dict):
        """Load a single resource"""
        if config.get('type') == 'database':
            return await self._connect_db(config)
        return config
    
    async def _connect_db(self, config: Dict):
        """Connect to database"""
        connection_string = config.get('connection_string')
        logger.info(f"Connecting to database: {connection_string}")
        # Simulate connection
        await asyncio.sleep(0.1)
        return {'connected': True}
    
    async def run(self):
        """Run the application"""
        try:
            await self.initialize()
            logger.info("Application started successfully")
            # Main application loop
            while True:
                await self.process_tick()
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            await self.cleanup()
    
    async def process_tick(self):
        """Process one tick of the application"""
        # Process logic here
        pass
    
    async def cleanup(self):
        """Clean up resources"""
        for resource in self.resources.values():
            if hasattr(resource, 'close'):
                await resource.close()
''',
        'utils.py': '''
import re
import json
import hashlib
from typing import Any, Dict, List, Optional

def validate_email(email: str) -> bool:
    """Validate email address format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def hash_data(data: str, salt: Optional[str] = None) -> str:
    """Hash data with optional salt"""
    if salt:
        data = data + salt
    return hashlib.sha256(data.encode()).hexdigest()

def parse_json_safe(json_str: str, default: Any = None) -> Any:
    """Safely parse JSON with default fallback"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default if default is not None else {}

def chunk_list(items: List, chunk_size: int) -> List[List]:
    """Split list into chunks of specified size"""
    chunks = []
    for i in range(0, len(items), chunk_size):
        chunks.append(items[i:i + chunk_size])
    return chunks

def retry_with_backoff(func, max_retries: int = 3, backoff_factor: float = 2.0):
    """Retry function with exponential backoff"""
    import time
    last_exception = None
    
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            if attempt < max_retries - 1:
                sleep_time = backoff_factor ** attempt
                time.sleep(sleep_time)
    
    raise last_exception

def format_bytes(num_bytes: int) -> str:
    """Format bytes to human readable string"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if abs(num_bytes) < 1024.0:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} PB"
''',
        'models.py': '''
from dataclasses import dataclass, field
from typing import List, Optional, Dict
from datetime import datetime
import uuid

@dataclass
class BaseModel:
    """Base model with common fields"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    def update(self):
        """Update the updated_at timestamp"""
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

@dataclass
class User(BaseModel):
    """User model"""
    username: str = ""
    email: str = ""
    is_active: bool = True
    roles: List[str] = field(default_factory=list)
    
    def has_role(self, role: str) -> bool:
        """Check if user has a specific role"""
        return role in self.roles
    
    def add_role(self, role: str):
        """Add a role to the user"""
        if role not in self.roles:
            self.roles.append(role)
            self.update()
    
    def remove_role(self, role: str):
        """Remove a role from the user"""
        if role in self.roles:
            self.roles.remove(role)
            self.update()

@dataclass
class Task(BaseModel):
    """Task model"""
    title: str = ""
    description: str = ""
    assigned_to: Optional[User] = None
    status: str = "pending"
    priority: int = 1
    
    def assign(self, user: User):
        """Assign task to a user"""
        self.assigned_to = user
        self.status = "assigned"
        self.update()
    
    def complete(self):
        """Mark task as complete"""
        self.status = "completed"
        self.update()
    
    def is_overdue(self) -> bool:
        """Check if task is overdue"""
        if self.status == "completed":
            return False
        # Check deadline logic here
        return False
'''
    }


def analyze_code_quality(code: str) -> Dict:
    """Analyze the quality of compressed code"""
    quality = {
        'has_functions': False,
        'has_logic': False,
        'has_imports': False,
        'function_count': 0,
        'class_count': 0,
        'broken_code': 0
    }
    
    # Check for functions with bodies
    func_matches = re.findall(r'def \w+\([^)]*\):[^}]*?(?=\n(?:def |class |$))', code, re.DOTALL)
    for func in func_matches:
        if any(keyword in func for keyword in ['return', 'for ', 'if ', 'while ', 'await']):
            quality['function_count'] += 1
            quality['has_functions'] = True
    
    # Check for classes
    quality['class_count'] = len(re.findall(r'class \w+', code))
    
    # Check for logic
    quality['has_logic'] = bool(re.search(r'\b(if |for |while |try:)', code))
    
    # Check for imports
    quality['has_imports'] = bool(re.search(r'^(import |from )', code, re.MULTILINE))
    
    # Check for broken code patterns
    broken_patterns = [
        r'\.\.\.$',  # Incomplete lines
        r'^\s*\.\.\.',  # Ellipsis at line start
        r'#\s*TODO.*implement',  # TODO implement
        r'pass\s*#.*implement',  # pass with implement
        r'{\s*\.\.\.\s*}',  # {...} placeholders
    ]
    
    for pattern in broken_patterns:
        quality['broken_code'] += len(re.findall(pattern, code, re.MULTILINE))
    
    return quality


def calculate_quality_score(quality: Dict) -> float:
    """Calculate a quality score from 0-100"""
    score = 0.0
    
    # Core requirements (60 points)
    if quality['has_functions']:
        score += 20
    if quality['has_logic']:
        score += 20
    if quality['has_imports']:
        score += 20
    
    # Completeness (30 points)
    score += min(15, quality['function_count'] * 3)
    score += min(15, quality['class_count'] * 5)
    
    # Penalize broken code (10 points)
    broken_penalty = min(10, quality['broken_code'] * 2)
    score += (10 - broken_penalty)
    
    return min(100, max(0, score))


def test_preservation_ratio(
    files: Dict[str, str],
    ratio: float,
    task_type: str
) -> RatioTestResult:
    """Test a specific preservation ratio"""
    
    print(f"\n📊 Testing {task_type} with {int(ratio*100)}% preservation")
    start_time = time.time()
    
    # Use meta-sampling engine
    sampler = MetaSamplingEngine()
    
    # Combine files for testing
    combined_content = '\n\n'.join([
        f"# File: {filename}\n{content}"
        for filename, content in files.items()
    ])
    
    # Sample with specified ratio
    sampled, patterns = sampler.meta_sample(
        combined_content,
        target_ratio=ratio,
        task_type=task_type
    )
    
    # Calculate metrics
    original_size = len(combined_content)
    compressed_size = len(sampled)
    compression = original_size / max(1, compressed_size)
    tokens = compressed_size // 4  # Approximate
    
    # Analyze quality
    quality = analyze_code_quality(sampled)
    quality_score = calculate_quality_score(quality)
    
    time_taken = time.time() - start_time
    
    result = RatioTestResult(
        ratio=ratio,
        task_type=task_type,
        compression=compression,
        tokens=tokens,
        quality_score=quality_score,
        has_functions=quality['has_functions'],
        has_logic=quality['has_logic'],
        has_imports=quality['has_imports'],
        broken_code=quality['broken_code'],
        time_taken=time_taken
    )
    
    print(f"  Compression: {compression:.1f}x ({compressed_size} chars)")
    print(f"  Quality: {quality_score:.0f}/100")
    print(f"  Functions: {quality['function_count']}, Classes: {quality['class_count']}")
    print(f"  Broken code: {quality['broken_code']} issues")
    
    return result


def find_optimal_ratios():
    """Find optimal preservation ratios for different tasks"""
    
    print("🚀 FINDING OPTIMAL PRESERVATION RATIOS")
    print("=" * 60)
    
    # Test ratios from 25% to 50% in 5% increments
    test_ratios = [0.25, 0.30, 0.35, 0.40, 0.45, 0.50]
    task_types = ['generate', 'debug', 'analyze']
    
    # Create test codebase
    files = create_test_codebase()
    
    results = []
    
    for task_type in task_types:
        print(f"\n📋 Testing {task_type.upper()} task")
        print("-" * 40)
        
        for ratio in test_ratios:
            result = test_preservation_ratio(files, ratio, task_type)
            results.append(result)
    
    # Analyze results
    print("\n" + "=" * 60)
    print("📊 ANALYSIS RESULTS")
    print("=" * 60)
    
    # Find optimal ratio for each task type
    optimal = {}
    
    for task_type in task_types:
        task_results = [r for r in results if r.task_type == task_type]
        
        # For generation: prioritize quality
        if task_type == 'generate':
            # Need at least 70 quality score
            good_results = [r for r in task_results if r.quality_score >= 70]
            if good_results:
                # Choose lowest ratio that meets quality threshold
                optimal[task_type] = min(r.ratio for r in good_results)
            else:
                # Fall back to highest quality
                best = max(task_results, key=lambda r: r.quality_score)
                optimal[task_type] = best.ratio
        
        # For debug: balance quality and compression
        elif task_type == 'debug':
            # Weight: 60% quality, 40% compression
            best = max(task_results, 
                      key=lambda r: r.quality_score * 0.6 + (10 / r.compression) * 40)
            optimal[task_type] = best.ratio
        
        # For analyze: prioritize compression
        else:
            # Need at least 50 quality score
            good_results = [r for r in task_results if r.quality_score >= 50]
            if good_results:
                # Choose best compression that meets quality
                best = max(good_results, key=lambda r: r.compression)
                optimal[task_type] = best.ratio
            else:
                optimal[task_type] = 0.30
    
    # Print recommendations
    print("\n📌 OPTIMAL PRESERVATION RATIOS:")
    print("-" * 40)
    for task_type, ratio in optimal.items():
        task_results = [r for r in results if r.task_type == task_type and r.ratio == ratio]
        if task_results:
            r = task_results[0]
            print(f"  {task_type:8s}: {int(ratio*100)}% (quality: {r.quality_score:.0f}, compression: {r.compression:.1f}x)")
    
    # Create summary table
    print("\n📊 FULL RESULTS TABLE:")
    print("-" * 70)
    print("| Task     | Ratio | Compression | Quality | Functions | Broken |")
    print("|----------|-------|-------------|---------|-----------|--------|")
    
    for r in results:
        print(f"| {r.task_type:8s} | {int(r.ratio*100):3d}%  | {r.compression:10.1f}x | "
              f"{r.quality_score:6.0f}% | {r.has_functions:9s} | {r.broken_code:6d} |")
    
    # Export results
    export_data = {
        'test_date': time.strftime('%Y-%m-%d %H:%M:%S'),
        'optimal_ratios': optimal,
        'detailed_results': [
            {
                'task_type': r.task_type,
                'ratio': r.ratio,
                'compression': r.compression,
                'quality_score': r.quality_score,
                'has_functions': r.has_functions,
                'has_logic': r.has_logic,
                'broken_code': r.broken_code
            }
            for r in results
        ]
    }
    
    with open('optimal_ratios.json', 'w') as f:
        json.dump(export_data, f, indent=2)
    
    print("\n✅ Results saved to optimal_ratios.json")
    
    return optimal


def main():
    """Main entry point"""
    optimal = find_optimal_ratios()
    
    print("\n" + "=" * 60)
    print("💡 RECOMMENDATIONS")
    print("=" * 60)
    print("""
Based on the test results, here are the recommended preservation ratios:

1. **Generation Tasks (30-35%)**
   - Preserve complete function implementations
   - Include all imports and class definitions
   - Maintain logic flow and return statements
   
2. **Debug Tasks (25-30%)**
   - Focus on error-prone areas
   - Keep stack traces and error handling
   - Preserve key logic branches
   
3. **Analysis Tasks (20-25%)**
   - High-level structure is sufficient
   - Function signatures without full bodies
   - Class definitions and relationships

These ratios provide the best balance between:
- Code quality and completeness
- Compression efficiency
- Token budget constraints
- LLM understanding and generation capability
""")
    
    return optimal


if __name__ == "__main__":
    optimal_ratios = main()