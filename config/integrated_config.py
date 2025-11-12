"""
Enhanced Configuration System for Integrated Features
Extends the basic settings with advanced feature configuration
"""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

# Import base settings
try:
    from config.settings import settings as base_settings
except ImportError:
    # Fallback settings
    class BaseSettings:
        OLLAMA_HOST = "http://localhost:11434"
        REDIS_HOST = "localhost"
        REDIS_PORT = 6379
        REDIS_DB = 0
        SQLITE_PATH = "./hydracompress.db"
    base_settings = BaseSettings()

class FeatureMode(Enum):
    """Feature activation modes"""
    DISABLED = "disabled"
    BASIC = "basic"
    ADVANCED = "advanced"
    EXPERIMENTAL = "experimental"

class PerformanceProfile(Enum):
    """System performance profiles"""
    LOW_RESOURCE = "low_resource"      # Minimal features, <1GB RAM
    BALANCED = "balanced"              # Standard features, 2-4GB RAM
    HIGH_PERFORMANCE = "high_performance"  # All features, 8GB+ RAM
    DEVELOPMENT = "development"        # All features + debugging

@dataclass
class IntegratedSettings:
    """Comprehensive settings for all HydraCompress features"""
    
    # Base configuration (from original settings)
    ollama_host: str = field(default_factory=lambda: base_settings.OLLAMA_HOST)
    redis_host: str = field(default_factory=lambda: base_settings.REDIS_HOST)
    redis_port: int = field(default_factory=lambda: base_settings.REDIS_PORT)
    redis_db: int = field(default_factory=lambda: base_settings.REDIS_DB)
    sqlite_path: str = field(default_factory=lambda: base_settings.SQLITE_PATH)
    
    # Performance profile
    performance_profile: PerformanceProfile = PerformanceProfile.BALANCED
    
    # Feature activation levels
    cross_reference_mode: FeatureMode = FeatureMode.ADVANCED
    advanced_tokens_mode: FeatureMode = FeatureMode.ADVANCED
    learning_system_mode: FeatureMode = FeatureMode.ADVANCED
    predictive_context_mode: FeatureMode = FeatureMode.ADVANCED
    weight_caching_mode: FeatureMode = FeatureMode.BASIC
    weight_sharding_mode: FeatureMode = FeatureMode.BASIC
    lazy_loading_mode: FeatureMode = FeatureMode.ADVANCED
    multimodal_mode: FeatureMode = FeatureMode.ADVANCED
    storage_optimizer_mode: FeatureMode = FeatureMode.BASIC
    enhanced_dynamic_mode: FeatureMode = FeatureMode.ADVANCED
    intelligent_workflow_mode: FeatureMode = FeatureMode.ADVANCED
    hierarchical_memory_mode: FeatureMode = FeatureMode.ADVANCED
    
    # Resource limits based on profile
    max_memory_usage_gb: float = field(init=False)
    max_concurrent_operations: int = field(init=False)
    cache_size_gb: float = field(init=False)
    shard_size_mb: float = field(init=False)
    
    # Advanced feature parameters
    cross_reference_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_dead_code_detection': True,
        'enable_circular_reference_detection': True,
        'enable_coupling_analysis': True,
        'enable_optimization_suggestions': True,
        'max_analysis_depth': 10
    })
    
    token_analysis_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_multi_strategy_counting': True,
        'enable_smart_truncation': True,
        'enable_distribution_analysis': True,
        'enable_compression_rating': True,
        'strategy_weights': {
            'whitespace': 0.1,
            'simple_split': 0.2,
            'regex_based': 0.3,
            'heuristic': 0.4
        }
    })
    
    learning_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_strategy_learning': True,
        'enable_performance_tracking': True,
        'enable_adaptive_thresholds': True,
        'learning_rate': 0.1,
        'history_retention_days': 30,
        'min_samples_for_learning': 10
    })
    
    predictive_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_context_prediction': True,
        'enable_preloading': True,
        'enable_sequence_prediction': True,
        'prediction_algorithms': ['markov', 'frequency', 'semantic', 'pattern'],
        'preload_threshold': 0.7,
        'max_preload_contexts': 5
    })
    
    weight_cache_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_mmap': True,
        'enable_async_loading': True,
        'enable_quantization': True,
        'enable_compression': True,
        'cache_ttl_hours': 24,
        'cleanup_interval_minutes': 30
    })
    
    sharding_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_parallel_loading': True,
        'enable_load_balancing': True,
        'enable_fault_tolerance': True,
        'num_cache_nodes': 3,
        'replication_factor': 2,
        'health_check_interval_s': 60
    })
    
    multimodal_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_code_optimization': True,
        'enable_config_optimization': True,
        'enable_test_optimization': True,
        'enable_content_type_detection': True,
        'compression_targets': {
            'code': 50.0,     # Target 50x for code
            'config': 8.0,    # Target 8x for configs
            'test': 20.0,     # Target 20x for tests
            'prose': 3.0      # Target 3x for prose
        }
    })
    
    storage_optimizer_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_tiered_storage': True,
        'enable_cost_optimization': True,
        'enable_access_prediction': True,
        'enable_automatic_migration': True,
        'hot_tier_ttl_hours': 24,
        'warm_tier_ttl_days': 7,
        'cold_tier_ttl_days': 30
    })
    
    dynamic_system_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_knapsack_optimization': True,
        'enable_iterative_improvement': True,
        'enable_quality_feedback': True,
        'enable_adaptive_strategies': True,
        'max_optimization_iterations': 5,
        'quality_improvement_threshold': 0.05
    })
    
    workflow_config: Dict[str, Any] = field(default_factory=lambda: {
        'enable_intent_detection': True,
        'enable_context_analysis': True,
        'enable_auto_workflow': True,
        'enable_learning_integration': True,
        'supported_intents': [
            'generate', 'debug', 'explain', 'refactor', 
            'fix', 'optimize', 'add_feature', 'tests'
        ],
        'confidence_threshold': 0.7
    })
    
    # Monitoring and debugging
    enable_performance_monitoring: bool = True
    enable_feature_metrics: bool = True
    enable_debug_logging: bool = False
    metrics_collection_interval_s: int = 60
    
    # Safety limits
    max_compression_ratio: float = 30.0  # Changed from 126.0 to 30.0 max
    min_fidelity_threshold: float = 0.70
    max_pattern_replacement_ratio: float = 0.30
    emergency_fallback_enabled: bool = True
    min_chars_per_file: int = 500  # Minimum 500 characters per file for generation
    min_preservation_generate: float = 0.30  # Minimum 30% preservation for generation tasks
    
    def __post_init__(self):
        """Set resource limits based on performance profile"""
        if self.performance_profile == PerformanceProfile.LOW_RESOURCE:
            self.max_memory_usage_gb = 1.0
            self.max_concurrent_operations = 2
            self.cache_size_gb = 0.1
            self.shard_size_mb = 10.0
            # Disable resource-intensive features
            self.weight_caching_mode = FeatureMode.DISABLED
            self.weight_sharding_mode = FeatureMode.DISABLED
            self.hierarchical_memory_mode = FeatureMode.BASIC
            
        elif self.performance_profile == PerformanceProfile.BALANCED:
            self.max_memory_usage_gb = 4.0
            self.max_concurrent_operations = 5
            self.cache_size_gb = 0.5
            self.shard_size_mb = 50.0
            
        elif self.performance_profile == PerformanceProfile.HIGH_PERFORMANCE:
            self.max_memory_usage_gb = 16.0
            self.max_concurrent_operations = 20
            self.cache_size_gb = 4.0
            self.shard_size_mb = 100.0
            # Enable all experimental features
            self.cross_reference_mode = FeatureMode.EXPERIMENTAL
            self.enhanced_dynamic_mode = FeatureMode.EXPERIMENTAL
            
        elif self.performance_profile == PerformanceProfile.DEVELOPMENT:
            self.max_memory_usage_gb = 8.0
            self.max_concurrent_operations = 10
            self.cache_size_gb = 2.0
            self.shard_size_mb = 50.0
            self.enable_debug_logging = True
            self.enable_performance_monitoring = True
            # Enable experimental features for testing
            for attr_name in dir(self):
                if attr_name.endswith('_mode') and isinstance(getattr(self, attr_name), FeatureMode):
                    if getattr(self, attr_name) == FeatureMode.ADVANCED:
                        setattr(self, attr_name, FeatureMode.EXPERIMENTAL)
    
    @classmethod
    def from_environment(cls) -> 'IntegratedSettings':
        """Create settings from environment variables"""
        settings = cls()
        
        # Override with environment variables
        settings.performance_profile = PerformanceProfile(
            os.getenv('HYDRA_PERFORMANCE_PROFILE', settings.performance_profile.value)
        )
        
        # Feature modes from environment
        for feature in ['cross_reference', 'advanced_tokens', 'learning_system', 
                       'predictive_context', 'weight_caching', 'weight_sharding',
                       'lazy_loading', 'multimodal', 'storage_optimizer',
                       'enhanced_dynamic', 'intelligent_workflow', 'hierarchical_memory']:
            env_var = f'HYDRA_{feature.upper()}_MODE'
            if os.getenv(env_var):
                mode_attr = f'{feature}_mode'
                if hasattr(settings, mode_attr):
                    setattr(settings, mode_attr, FeatureMode(os.getenv(env_var)))
        
        # Resource limits
        if os.getenv('HYDRA_MAX_MEMORY_GB'):
            settings.max_memory_usage_gb = float(os.getenv('HYDRA_MAX_MEMORY_GB'))
        
        if os.getenv('HYDRA_MAX_CONCURRENT_OPS'):
            settings.max_concurrent_operations = int(os.getenv('HYDRA_MAX_CONCURRENT_OPS'))
        
        # Debug settings
        settings.enable_debug_logging = os.getenv('HYDRA_DEBUG', '').lower() == 'true'
        
        return settings
    
    @classmethod
    def for_low_resource(cls) -> 'IntegratedSettings':
        """Optimized settings for resource-constrained environments"""
        settings = cls()
        settings.performance_profile = PerformanceProfile.LOW_RESOURCE
        settings.__post_init__()  # Apply profile settings
        return settings
    
    @classmethod
    def for_development(cls) -> 'IntegratedSettings':
        """Settings optimized for development and testing"""
        settings = cls()
        settings.performance_profile = PerformanceProfile.DEVELOPMENT
        settings.__post_init__()  # Apply profile settings
        return settings
    
    @classmethod  
    def for_production(cls) -> 'IntegratedSettings':
        """Settings optimized for production use"""
        settings = cls()
        settings.performance_profile = PerformanceProfile.HIGH_PERFORMANCE
        settings.enable_debug_logging = False
        settings.emergency_fallback_enabled = True
        settings.__post_init__()  # Apply profile settings
        return settings
    
    def get_feature_config(self, feature_name: str) -> Dict[str, Any]:
        """Get configuration for a specific feature"""
        config_attr = f'{feature_name}_config'
        if hasattr(self, config_attr):
            return getattr(self, config_attr)
        return {}
    
    def is_feature_enabled(self, feature_name: str) -> bool:
        """Check if a feature is enabled"""
        mode_attr = f'{feature_name}_mode'
        if hasattr(self, mode_attr):
            mode = getattr(self, mode_attr)
            return mode != FeatureMode.DISABLED
        return False
    
    def get_feature_mode(self, feature_name: str) -> FeatureMode:
        """Get the mode for a specific feature"""
        mode_attr = f'{feature_name}_mode'
        if hasattr(self, mode_attr):
            return getattr(self, mode_attr)
        return FeatureMode.DISABLED
    
    def to_integration_config(self):
        """Convert to IntegrationConfig for the integrated features system"""
        try:
            from core.integrated_features import IntegrationConfig
            
            return IntegrationConfig(
                enable_cross_reference=self.is_feature_enabled('cross_reference'),
                enable_advanced_tokens=self.is_feature_enabled('advanced_tokens'),
                enable_learning=self.is_feature_enabled('learning_system'),
                enable_predictive_context=self.is_feature_enabled('predictive_context'),
                enable_weight_caching=self.is_feature_enabled('weight_caching'),
                enable_weight_sharding=self.is_feature_enabled('weight_sharding'),
                enable_lazy_loading=self.is_feature_enabled('lazy_loading'),
                enable_multimodal=self.is_feature_enabled('multimodal'),
                enable_storage_optimizer=self.is_feature_enabled('storage_optimizer'),
                enable_enhanced_dynamic=self.is_feature_enabled('enhanced_dynamic'),
                enable_intelligent_workflow=self.is_feature_enabled('intelligent_workflow'),
                enable_hierarchical_memory=self.is_feature_enabled('hierarchical_memory'),
                
                max_memory_usage_gb=self.max_memory_usage_gb,
                max_concurrent_operations=self.max_concurrent_operations,
                cache_size_gb=self.cache_size_gb,
                shard_size_mb=self.shard_size_mb
            )
        except ImportError:
            return None
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of current configuration"""
        enabled_features = []
        disabled_features = []
        
        for attr_name in dir(self):
            if attr_name.endswith('_mode') and isinstance(getattr(self, attr_name), FeatureMode):
                feature_name = attr_name.replace('_mode', '')
                mode = getattr(self, attr_name)
                if mode == FeatureMode.DISABLED:
                    disabled_features.append(feature_name)
                else:
                    enabled_features.append(f"{feature_name} ({mode.value})")
        
        return {
            'performance_profile': self.performance_profile.value,
            'enabled_features': enabled_features,
            'disabled_features': disabled_features,
            'resource_limits': {
                'max_memory_gb': self.max_memory_usage_gb,
                'max_concurrent_ops': self.max_concurrent_operations,
                'cache_size_gb': self.cache_size_gb,
                'shard_size_mb': self.shard_size_mb
            },
            'safety_settings': {
                'max_compression_ratio': self.max_compression_ratio,
                'min_fidelity_threshold': self.min_fidelity_threshold,
                'emergency_fallback': self.emergency_fallback_enabled
            }
        }

# Global settings instance
integrated_settings = IntegratedSettings.from_environment()

# Convenience functions
def get_integrated_settings() -> IntegratedSettings:
    """Get the global integrated settings"""
    return integrated_settings

def configure_for_environment(profile: PerformanceProfile) -> IntegratedSettings:
    """Configure settings for a specific environment"""
    global integrated_settings
    
    if profile == PerformanceProfile.LOW_RESOURCE:
        integrated_settings = IntegratedSettings.for_low_resource()
    elif profile == PerformanceProfile.DEVELOPMENT:
        integrated_settings = IntegratedSettings.for_development()
    elif profile == PerformanceProfile.HIGH_PERFORMANCE:
        integrated_settings = IntegratedSettings.for_production()
    else:
        integrated_settings = IntegratedSettings()
        integrated_settings.performance_profile = profile
        integrated_settings.__post_init__()
    
    return integrated_settings

if __name__ == "__main__":
    # Demo of configuration system
    print("🔧 HydraCompress Integrated Configuration Demo")
    
    # Show current settings
    settings = get_integrated_settings()
    summary = settings.get_summary()
    
    print(f"\n📊 Current Configuration:")
    print(f"  Performance Profile: {summary['performance_profile']}")
    print(f"  Enabled Features: {len(summary['enabled_features'])}")
    for feature in summary['enabled_features']:
        print(f"    ✅ {feature}")
    
    if summary['disabled_features']:
        print(f"  Disabled Features: {len(summary['disabled_features'])}")
        for feature in summary['disabled_features']:
            print(f"    ❌ {feature}")
    
    print(f"\n💾 Resource Limits:")
    limits = summary['resource_limits']
    print(f"  Max Memory: {limits['max_memory_gb']:.1f}GB")
    print(f"  Max Concurrent Ops: {limits['max_concurrent_ops']}")
    print(f"  Cache Size: {limits['cache_size_gb']:.1f}GB")
    print(f"  Shard Size: {limits['shard_size_mb']:.1f}MB")
    
    print(f"\n🛡️ Safety Settings:")
    safety = summary['safety_settings']
    print(f"  Max Compression Ratio: {safety['max_compression_ratio']:.0f}x")
    print(f"  Min Fidelity: {safety['min_fidelity_threshold']:.0%}")
    print(f"  Emergency Fallback: {'✅' if safety['emergency_fallback'] else '❌'}")
    
    # Test environment configurations
    print(f"\n🧪 Testing Environment Configurations:")
    
    for profile in PerformanceProfile:
        test_settings = IntegratedSettings()
        test_settings.performance_profile = profile
        test_settings.__post_init__()
        
        enabled_count = sum(1 for attr in dir(test_settings) 
                          if attr.endswith('_mode') and 
                          isinstance(getattr(test_settings, attr), FeatureMode) and
                          getattr(test_settings, attr) != FeatureMode.DISABLED)
        
        print(f"  {profile.value}: {enabled_count} features, {test_settings.max_memory_usage_gb:.1f}GB RAM")