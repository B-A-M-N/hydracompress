"""
Learning System for Compression Strategy Optimization
Learns from compression history to optimize future compressions
"""

import json
import pickle
import os
import time
from typing import Dict, List, Tuple, Optional
from collections import defaultdict, deque
import numpy as np
from datetime import datetime, timedelta

class CompressionLearningSystem:
    """
    Learns optimal compression strategies from historical data
    """
    
    def __init__(self, history_dir: str = "./compression_history"):
        self.history_dir = history_dir
        os.makedirs(history_dir, exist_ok=True)
        
        # Learning data structures
        self.strategy_performance = defaultdict(lambda: {
            'successes': 0,
            'total': 0,
            'avg_ratio': 0.0,
            'avg_time': 0.0,
            'ratios': deque(maxlen=100),  # Keep last 100 ratios
            'times': deque(maxlen=100)
        })
        
        self.content_type_patterns = defaultdict(lambda: {
            'best_strategy': None,
            'best_ratio': 0.0,
            'samples': 0
        })
        
        self.file_extension_strategies = defaultdict(lambda: defaultdict(float))
        
        # Pattern recognition for content
        self.content_features = {}
        
        # Learned thresholds
        self.learned_thresholds = {
            'repetition_threshold': 0.3,  # Will be adjusted
            'pattern_density_threshold': 0.5,
            'semantic_similarity_threshold': 0.7
        }
        
        # Performance tracking
        self.session_metrics = []
        self.improvement_over_time = []
        
        # Load historical data
        self.load_history()
    
    def record_compression(self, content_features: Dict, strategy: str, 
                          metrics: Dict, file_info: Dict = None) -> None:
        """
        Record a compression attempt for learning
        
        Args:
            content_features: Features of the content (repetition, density, etc.)
            strategy: Strategy used
            metrics: Compression metrics (ratio, time, etc.)
            file_info: Optional file information
        """
        # Update strategy performance
        perf = self.strategy_performance[strategy]
        perf['total'] += 1
        
        ratio = metrics.get('compression_ratio', metrics.get('char_ratio', 1.0))
        time_ms = metrics.get('processing_time_ms', metrics.get('time', 0) * 1000)
        
        if ratio > 1.0:  # Successful compression
            perf['successes'] += 1
        
        perf['ratios'].append(ratio)
        perf['times'].append(time_ms)
        perf['avg_ratio'] = np.mean(perf['ratios'])
        perf['avg_time'] = np.mean(perf['times'])
        
        # Learn content type patterns
        content_type = content_features.get('content_type', 'unknown')
        if ratio > self.content_type_patterns[content_type]['best_ratio']:
            self.content_type_patterns[content_type]['best_strategy'] = strategy
            self.content_type_patterns[content_type]['best_ratio'] = ratio
        self.content_type_patterns[content_type]['samples'] += 1
        
        # Learn file extension preferences
        if file_info and 'extension' in file_info:
            ext = file_info['extension']
            self.file_extension_strategies[ext][strategy] = max(
                self.file_extension_strategies[ext][strategy],
                ratio
            )
        
        # Record session metric
        self.session_metrics.append({
            'timestamp': time.time(),
            'strategy': strategy,
            'ratio': ratio,
            'time_ms': time_ms,
            'features': content_features,
            'file_info': file_info
        })
        
        # Adjust thresholds based on performance
        self._adjust_thresholds(content_features, ratio)
        
        # Save periodically
        if len(self.session_metrics) % 10 == 0:
            self.save_history()
    
    def predict_best_strategy(self, content_features: Dict, 
                            file_info: Dict = None) -> Tuple[str, float]:
        """
        Predict the best compression strategy for given content
        
        Returns:
            (strategy_name, confidence_score)
        """
        # Feature extraction
        repetition = content_features.get('repetition_score', 0)
        pattern_density = content_features.get('pattern_density', 0)
        semantic_sim = content_features.get('semantic_similarity', 0)
        content_type = content_features.get('content_type', 'unknown')
        
        # Score each strategy based on historical performance
        strategy_scores = {}
        
        # 1. Check file extension history
        if file_info and 'extension' in file_info:
            ext = file_info['extension']
            if ext in self.file_extension_strategies:
                for strategy, ratio in self.file_extension_strategies[ext].items():
                    strategy_scores[strategy] = ratio * 1.2  # Boost for file type match
        
        # 2. Check content type history
        if content_type in self.content_type_patterns:
            best = self.content_type_patterns[content_type]['best_strategy']
            if best:
                strategy_scores[best] = strategy_scores.get(best, 0) + \
                                       self.content_type_patterns[content_type]['best_ratio']
        
        # 3. Apply learned thresholds
        if repetition > self.learned_thresholds['repetition_threshold']:
            # High repetition -> aggressive/maximum compression
            strategy_scores['maximum'] = strategy_scores.get('maximum', 0) + repetition * 100
            strategy_scores['aggressive'] = strategy_scores.get('aggressive', 0) + repetition * 80
        
        if pattern_density > self.learned_thresholds['pattern_density_threshold']:
            # High pattern density -> pattern extraction
            strategy_scores['pattern_extraction'] = strategy_scores.get('pattern_extraction', 0) + pattern_density * 50
        
        if semantic_sim > self.learned_thresholds['semantic_similarity_threshold']:
            # High semantic similarity -> semantic compression
            strategy_scores['semantic'] = strategy_scores.get('semantic', 0) + semantic_sim * 30
        
        # 4. Consider historical performance
        for strategy, perf in self.strategy_performance.items():
            if perf['total'] > 0:
                success_rate = perf['successes'] / perf['total']
                avg_ratio = perf['avg_ratio']
                
                # Weight by success rate and average ratio
                historical_score = success_rate * avg_ratio * 10
                strategy_scores[strategy] = strategy_scores.get(strategy, 0) + historical_score
        
        # 5. Default fallback scores
        if not strategy_scores:
            strategy_scores = {
                'pattern_extraction': 10,
                'aggressive': 8,
                'semantic': 5,
                'light': 3
            }
        
        # Find best strategy
        best_strategy = max(strategy_scores, key=strategy_scores.get)
        confidence = min(1.0, strategy_scores[best_strategy] / 100)
        
        return best_strategy, confidence
    
    def _adjust_thresholds(self, features: Dict, ratio: float) -> None:
        """Adjust learned thresholds based on performance"""
        # Adaptive threshold adjustment
        if ratio > 10:  # Very successful compression
            # Learn what features led to success
            repetition = features.get('repetition_score', 0)
            pattern_density = features.get('pattern_density', 0)
            
            # Adjust thresholds towards successful features
            if repetition > 0:
                self.learned_thresholds['repetition_threshold'] = \
                    0.9 * self.learned_thresholds['repetition_threshold'] + 0.1 * repetition
            
            if pattern_density > 0:
                self.learned_thresholds['pattern_density_threshold'] = \
                    0.9 * self.learned_thresholds['pattern_density_threshold'] + 0.1 * pattern_density
    
    def get_strategy_recommendations(self) -> Dict:
        """Get strategy recommendations based on learning"""
        recommendations = {}
        
        for strategy, perf in self.strategy_performance.items():
            if perf['total'] > 0:
                success_rate = perf['successes'] / perf['total']
                
                recommendations[strategy] = {
                    'success_rate': success_rate,
                    'average_ratio': perf['avg_ratio'],
                    'average_time_ms': perf['avg_time'],
                    'total_uses': perf['total'],
                    'recommendation': self._get_recommendation(success_rate, perf['avg_ratio'])
                }
        
        return recommendations
    
    def _get_recommendation(self, success_rate: float, avg_ratio: float) -> str:
        """Generate recommendation based on performance"""
        if success_rate > 0.8 and avg_ratio > 10:
            return "Highly recommended - excellent performance"
        elif success_rate > 0.6 and avg_ratio > 5:
            return "Recommended - good performance"
        elif success_rate > 0.4:
            return "Use selectively - moderate performance"
        else:
            return "Not recommended - poor performance"
    
    def analyze_improvement(self) -> Dict:
        """Analyze improvement over time"""
        if len(self.session_metrics) < 2:
            return {'status': 'insufficient_data'}
        
        # Group metrics by time periods
        now = time.time()
        day_ago = now - 86400
        week_ago = now - 604800
        
        recent_metrics = [m for m in self.session_metrics if m['timestamp'] > day_ago]
        week_metrics = [m for m in self.session_metrics if m['timestamp'] > week_ago]
        old_metrics = [m for m in self.session_metrics if m['timestamp'] <= week_ago]
        
        # Calculate improvements
        recent_avg = np.mean([m['ratio'] for m in recent_metrics]) if recent_metrics else 0
        week_avg = np.mean([m['ratio'] for m in week_metrics]) if week_metrics else 0
        old_avg = np.mean([m['ratio'] for m in old_metrics]) if old_metrics else 0
        
        improvement = {
            'recent_avg_ratio': recent_avg,
            'week_avg_ratio': week_avg,
            'historical_avg_ratio': old_avg,
            'improvement_percentage': ((recent_avg - old_avg) / max(1, old_avg)) * 100 if old_avg > 0 else 0,
            'trend': 'improving' if recent_avg > old_avg else 'declining',
            'best_recent_ratio': max([m['ratio'] for m in recent_metrics], default=0),
            'total_compressions': len(self.session_metrics)
        }
        
        return improvement
    
    def get_content_type_insights(self) -> Dict:
        """Get insights about content type performance"""
        insights = {}
        
        for content_type, data in self.content_type_patterns.items():
            if data['samples'] > 0:
                insights[content_type] = {
                    'best_strategy': data['best_strategy'],
                    'best_ratio_achieved': data['best_ratio'],
                    'sample_count': data['samples'],
                    'confidence': min(1.0, data['samples'] / 100)  # Confidence based on sample size
                }
        
        return insights
    
    def get_file_type_insights(self) -> Dict:
        """Get insights about file type performance"""
        insights = {}
        
        for ext, strategies in self.file_extension_strategies.items():
            if strategies:
                best_strategy = max(strategies, key=strategies.get)
                insights[ext] = {
                    'best_strategy': best_strategy,
                    'best_ratio': strategies[best_strategy],
                    'all_strategies': dict(strategies)
                }
        
        return insights
    
    def optimize_for_speed(self) -> List[str]:
        """Get strategies optimized for speed"""
        fast_strategies = []
        
        for strategy, perf in self.strategy_performance.items():
            if perf['total'] > 0 and perf['avg_time'] < 100:  # Less than 100ms
                fast_strategies.append((strategy, perf['avg_time']))
        
        # Sort by speed
        fast_strategies.sort(key=lambda x: x[1])
        
        return [s[0] for s in fast_strategies[:3]]  # Top 3 fastest
    
    def optimize_for_ratio(self) -> List[str]:
        """Get strategies optimized for compression ratio"""
        high_ratio_strategies = []
        
        for strategy, perf in self.strategy_performance.items():
            if perf['total'] > 0 and perf['avg_ratio'] > 5:
                high_ratio_strategies.append((strategy, perf['avg_ratio']))
        
        # Sort by ratio
        high_ratio_strategies.sort(key=lambda x: x[1], reverse=True)
        
        return [s[0] for s in high_ratio_strategies[:3]]  # Top 3 highest ratio
    
    def save_history(self) -> None:
        """Save learning history to disk"""
        history_file = os.path.join(self.history_dir, 'learning_data.pkl')
        
        try:
            with open(history_file, 'wb') as f:
                pickle.dump({
                    'strategy_performance': dict(self.strategy_performance),
                    'content_type_patterns': dict(self.content_type_patterns),
                    'file_extension_strategies': dict(self.file_extension_strategies),
                    'learned_thresholds': self.learned_thresholds,
                    'session_metrics': self.session_metrics[-1000:],  # Keep last 1000
                    'timestamp': time.time()
                }, f)
            
            # Also save human-readable summary
            summary_file = os.path.join(self.history_dir, 'learning_summary.json')
            with open(summary_file, 'w') as f:
                json.dump({
                    'recommendations': self.get_strategy_recommendations(),
                    'content_insights': self.get_content_type_insights(),
                    'file_insights': self.get_file_type_insights(),
                    'improvement': self.analyze_improvement(),
                    'learned_thresholds': self.learned_thresholds,
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2, default=str)
                
        except Exception as e:
            print(f"❌ Failed to save learning history: {e}")
    
    def load_history(self) -> None:
        """Load learning history from disk"""
        history_file = os.path.join(self.history_dir, 'learning_data.pkl')
        
        if os.path.exists(history_file):
            try:
                with open(history_file, 'rb') as f:
                    data = pickle.load(f)
                    
                    # Restore data structures
                    for k, v in data.get('strategy_performance', {}).items():
                        self.strategy_performance[k].update(v)
                        # Convert lists back to deques
                        self.strategy_performance[k]['ratios'] = deque(v.get('ratios', []), maxlen=100)
                        self.strategy_performance[k]['times'] = deque(v.get('times', []), maxlen=100)
                    
                    self.content_type_patterns.update(data.get('content_type_patterns', {}))
                    self.file_extension_strategies.update(data.get('file_extension_strategies', {}))
                    self.learned_thresholds.update(data.get('learned_thresholds', {}))
                    self.session_metrics = data.get('session_metrics', [])
                    
                print(f"✅ Loaded learning history with {len(self.session_metrics)} samples")
                
            except Exception as e:
                print(f"❌ Failed to load learning history: {e}")
    
    def reset_learning(self) -> None:
        """Reset all learned data"""
        self.strategy_performance.clear()
        self.content_type_patterns.clear()
        self.file_extension_strategies.clear()
        self.session_metrics.clear()
        self.learned_thresholds = {
            'repetition_threshold': 0.3,
            'pattern_density_threshold': 0.5,
            'semantic_similarity_threshold': 0.7
        }
        print("🔄 Learning system reset")
    
    def export_insights(self, output_file: str = None) -> str:
        """Export learning insights as a report"""
        report = []
        report.append("=" * 60)
        report.append("HYDRACOMPRESS LEARNING SYSTEM INSIGHTS")
        report.append("=" * 60)
        report.append(f"Generated: {datetime.now().isoformat()}")
        report.append(f"Total Compressions: {len(self.session_metrics)}")
        report.append("")
        
        # Strategy Performance
        report.append("STRATEGY PERFORMANCE")
        report.append("-" * 40)
        recommendations = self.get_strategy_recommendations()
        for strategy, data in recommendations.items():
            report.append(f"\n{strategy.upper()}:")
            report.append(f"  Success Rate: {data['success_rate']:.1%}")
            report.append(f"  Average Ratio: {data['average_ratio']:.1f}x")
            report.append(f"  Average Time: {data['average_time_ms']:.1f}ms")
            report.append(f"  Total Uses: {data['total_uses']}")
            report.append(f"  📊 {data['recommendation']}")
        
        # Improvement Analysis
        report.append("\n" + "=" * 60)
        report.append("IMPROVEMENT ANALYSIS")
        report.append("-" * 40)
        improvement = self.analyze_improvement()
        if improvement.get('status') != 'insufficient_data':
            report.append(f"Recent Average: {improvement['recent_avg_ratio']:.1f}x")
            report.append(f"Historical Average: {improvement['historical_avg_ratio']:.1f}x")
            report.append(f"Improvement: {improvement['improvement_percentage']:.1f}%")
            report.append(f"Trend: {improvement['trend'].upper()}")
        
        # Content Type Insights
        report.append("\n" + "=" * 60)
        report.append("CONTENT TYPE INSIGHTS")
        report.append("-" * 40)
        content_insights = self.get_content_type_insights()
        for content_type, data in content_insights.items():
            report.append(f"\n{content_type}:")
            report.append(f"  Best Strategy: {data['best_strategy']}")
            report.append(f"  Best Ratio: {data['best_ratio_achieved']:.1f}x")
            report.append(f"  Samples: {data['sample_count']}")
            report.append(f"  Confidence: {data['confidence']:.1%}")
        
        # File Type Insights
        report.append("\n" + "=" * 60)
        report.append("FILE TYPE INSIGHTS")
        report.append("-" * 40)
        file_insights = self.get_file_type_insights()
        for ext, data in file_insights.items():
            report.append(f"\n{ext}:")
            report.append(f"  Best Strategy: {data['best_strategy']}")
            report.append(f"  Best Ratio: {data['best_ratio']:.1f}x")
        
        # Learned Thresholds
        report.append("\n" + "=" * 60)
        report.append("LEARNED THRESHOLDS")
        report.append("-" * 40)
        for threshold, value in self.learned_thresholds.items():
            report.append(f"{threshold}: {value:.3f}")
        
        # Optimization Recommendations
        report.append("\n" + "=" * 60)
        report.append("OPTIMIZATION RECOMMENDATIONS")
        report.append("-" * 40)
        fast_strategies = self.optimize_for_speed()
        high_ratio_strategies = self.optimize_for_ratio()
        report.append(f"For Speed: {', '.join(fast_strategies)}")
        report.append(f"For Ratio: {', '.join(high_ratio_strategies)}")
        
        report_text = "\n".join(report)
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(report_text)
            print(f"✅ Insights exported to {output_file}")
        
        return report_text