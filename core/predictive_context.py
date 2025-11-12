"""
Predictive Context Loading System
Anticipates and preloads relevant context based on patterns
"""

import time
import numpy as np
from typing import Dict, List, Tuple, Optional, Set, Any
from collections import defaultdict, deque
from datetime import datetime, timedelta
import pickle
import os
import hashlib

class PredictiveContextLoader:
    """
    Predicts and preloads context based on access patterns
    """
    
    def __init__(self, cache_dir: str = "./predictive_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        
        # Access pattern tracking
        self.access_history = deque(maxlen=1000)  # Recent access history
        self.access_sequences = defaultdict(list)  # Document access sequences
        self.co_occurrence = defaultdict(lambda: defaultdict(int))  # Document co-occurrence
        
        # Prediction models
        self.transition_matrix = {}  # Document transition probabilities
        self.temporal_patterns = defaultdict(list)  # Time-based patterns
        self.query_patterns = defaultdict(set)  # Query to document mapping
        
        # Context graph
        self.context_graph = defaultdict(set)  # Document relationships
        self.document_features = {}  # Document feature vectors
        
        # Prediction cache
        self.prediction_cache = {}
        self.preloaded_contexts = {}
        
        # Performance tracking
        self.prediction_accuracy = deque(maxlen=100)
        self.cache_hits = 0
        self.cache_misses = 0
        
        # Load historical data
        self.load_patterns()
    
    def record_access(self, document_id: str, query: str = None, 
                     metadata: Dict = None) -> None:
        """
        Record document access for pattern learning
        
        Args:
            document_id: Accessed document
            query: Query that led to access
            metadata: Additional metadata (timestamp, user, etc.)
        """
        timestamp = time.time()
        
        # Record in history
        access_record = {
            'document_id': document_id,
            'query': query,
            'timestamp': timestamp,
            'metadata': metadata or {}
        }
        self.access_history.append(access_record)
        
        # Update sequences
        if len(self.access_history) > 1:
            prev_access = self.access_history[-2]
            prev_doc = prev_access['document_id']
            
            # Record transition
            self.access_sequences[prev_doc].append(document_id)
            
            # Update co-occurrence
            self.co_occurrence[prev_doc][document_id] += 1
            
            # Update transition matrix
            self._update_transition_probability(prev_doc, document_id)
        
        # Update temporal patterns
        hour = datetime.fromtimestamp(timestamp).hour
        self.temporal_patterns[hour].append(document_id)
        
        # Update query patterns
        if query:
            query_hash = self._hash_query(query)
            self.query_patterns[query_hash].add(document_id)
        
        # Update context graph
        self._update_context_graph(document_id, query)
        
        # Save periodically
        if len(self.access_history) % 50 == 0:
            self.save_patterns()
    
    def predict_next_contexts(self, current_context: str, 
                             query: str = None, n: int = 5) -> List[Tuple[str, float]]:
        """
        Predict next likely contexts
        
        Args:
            current_context: Current document/context
            query: Current query
            n: Number of predictions
        
        Returns:
            List of (document_id, probability) tuples
        """
        predictions = defaultdict(float)
        
        # 1. Transition-based prediction
        if current_context in self.transition_matrix:
            for next_doc, prob in self.transition_matrix[current_context].items():
                predictions[next_doc] += prob * 0.4  # Weight: 40%
        
        # 2. Query-based prediction
        if query:
            query_hash = self._hash_query(query)
            if query_hash in self.query_patterns:
                query_docs = self.query_patterns[query_hash]
                for doc in query_docs:
                    predictions[doc] += 0.3  # Weight: 30%
        
        # 3. Temporal prediction
        current_hour = datetime.now().hour
        if current_hour in self.temporal_patterns:
            temporal_docs = self.temporal_patterns[current_hour]
            doc_counts = defaultdict(int)
            for doc in temporal_docs:
                doc_counts[doc] += 1
            
            total = sum(doc_counts.values())
            for doc, count in doc_counts.items():
                predictions[doc] += (count / total) * 0.2  # Weight: 20%
        
        # 4. Graph-based prediction
        if current_context in self.context_graph:
            related = self.context_graph[current_context]
            for doc in related:
                predictions[doc] += 0.1  # Weight: 10%
        
        # Sort by probability
        sorted_predictions = sorted(predictions.items(), 
                                  key=lambda x: x[1], 
                                  reverse=True)
        
        return sorted_predictions[:n]
    
    def preload_predicted_contexts(self, current_context: str, 
                                  query: str = None) -> Dict[str, Any]:
        """
        Preload predicted contexts into memory
        
        Returns:
            Dictionary of preloaded contexts
        """
        predictions = self.predict_next_contexts(current_context, query)
        
        preloaded = {}
        for doc_id, probability in predictions:
            if probability > 0.3:  # Only preload high-probability contexts
                # Check if already in cache
                if doc_id in self.preloaded_contexts:
                    preloaded[doc_id] = self.preloaded_contexts[doc_id]
                    self.cache_hits += 1
                else:
                    # Load and cache
                    context = self._load_context(doc_id)
                    if context:
                        self.preloaded_contexts[doc_id] = {
                            'content': context,
                            'probability': probability,
                            'timestamp': time.time()
                        }
                        preloaded[doc_id] = self.preloaded_contexts[doc_id]
                    self.cache_misses += 1
        
        # Clean old cache entries
        self._clean_cache()
        
        return preloaded
    
    def predict_context_sequence(self, initial_context: str, 
                                steps: int = 3) -> List[List[Tuple[str, float]]]:
        """
        Predict a sequence of context accesses
        
        Args:
            initial_context: Starting context
            steps: Number of steps to predict
        
        Returns:
            List of predictions for each step
        """
        sequence = []
        current = initial_context
        
        for step in range(steps):
            predictions = self.predict_next_contexts(current, n=3)
            sequence.append(predictions)
            
            # Use top prediction for next step
            if predictions:
                current = predictions[0][0]
        
        return sequence
    
    def analyze_access_patterns(self) -> Dict:
        """
        Analyze access patterns for insights
        """
        if not self.access_history:
            return {'status': 'no_data'}
        
        # Calculate statistics
        total_accesses = len(self.access_history)
        unique_documents = len(set(a['document_id'] for a in self.access_history))
        
        # Find most common transitions
        all_transitions = []
        for src, destinations in self.co_occurrence.items():
            for dst, count in destinations.items():
                all_transitions.append((f"{src} → {dst}", count))
        
        all_transitions.sort(key=lambda x: x[1], reverse=True)
        top_transitions = all_transitions[:10]
        
        # Find most accessed documents
        doc_counts = defaultdict(int)
        for access in self.access_history:
            doc_counts[access['document_id']] += 1
        
        top_documents = sorted(doc_counts.items(), 
                             key=lambda x: x[1], 
                             reverse=True)[:10]
        
        # Temporal analysis
        hourly_access = defaultdict(int)
        for access in self.access_history:
            hour = datetime.fromtimestamp(access['timestamp']).hour
            hourly_access[hour] += 1
        
        peak_hour = max(hourly_access, key=hourly_access.get) if hourly_access else None
        
        # Cache performance
        cache_ratio = self.cache_hits / max(1, self.cache_hits + self.cache_misses)
        
        return {
            'total_accesses': total_accesses,
            'unique_documents': unique_documents,
            'top_transitions': top_transitions,
            'top_documents': top_documents,
            'peak_hour': peak_hour,
            'cache_hit_ratio': cache_ratio,
            'prediction_accuracy': np.mean(self.prediction_accuracy) if self.prediction_accuracy else 0
        }
    
    def _update_transition_probability(self, from_doc: str, to_doc: str) -> None:
        """Update document transition probabilities"""
        if from_doc not in self.transition_matrix:
            self.transition_matrix[from_doc] = {}
        
        # Count total transitions from this document
        total_transitions = sum(self.co_occurrence[from_doc].values())
        
        # Update probabilities
        for dest, count in self.co_occurrence[from_doc].items():
            self.transition_matrix[from_doc][dest] = count / total_transitions
    
    def _update_context_graph(self, document_id: str, query: str = None) -> None:
        """Update context relationship graph"""
        # Link to previous document
        if len(self.access_history) > 1:
            prev_doc = self.access_history[-2]['document_id']
            self.context_graph[prev_doc].add(document_id)
            self.context_graph[document_id].add(prev_doc)
        
        # Link documents accessed with similar queries
        if query:
            query_hash = self._hash_query(query)
            related_docs = self.query_patterns[query_hash]
            for doc in related_docs:
                if doc != document_id:
                    self.context_graph[document_id].add(doc)
                    self.context_graph[doc].add(document_id)
    
    def _hash_query(self, query: str) -> str:
        """Hash query for consistent identification"""
        # Normalize query
        normalized = query.lower().strip()
        # Extract key terms (simple approach)
        terms = sorted(normalized.split())
        key_terms = ' '.join(terms[:5])  # Use first 5 terms
        return hashlib.md5(key_terms.encode()).hexdigest()[:8]
    
    def _load_context(self, document_id: str) -> Optional[str]:
        """Load context from storage (placeholder)"""
        # In real implementation, would load from database/filesystem
        return f"Context for {document_id}"
    
    def _clean_cache(self) -> None:
        """Clean old cache entries"""
        current_time = time.time()
        max_age = 3600  # 1 hour
        
        to_remove = []
        for doc_id, data in self.preloaded_contexts.items():
            if current_time - data['timestamp'] > max_age:
                to_remove.append(doc_id)
        
        for doc_id in to_remove:
            del self.preloaded_contexts[doc_id]
    
    def evaluate_prediction(self, predicted: List[str], actual: str) -> float:
        """
        Evaluate prediction accuracy
        
        Args:
            predicted: List of predicted document IDs
            actual: Actually accessed document
        
        Returns:
            Accuracy score (0-1)
        """
        if not predicted:
            return 0.0
        
        # Check if actual is in predictions
        if actual in predicted:
            # Higher score for higher rank
            rank = predicted.index(actual)
            score = 1.0 / (rank + 1)
        else:
            score = 0.0
        
        # Record accuracy
        self.prediction_accuracy.append(score)
        
        return score
    
    def get_recommendation_confidence(self, document_id: str) -> float:
        """
        Get confidence score for a document recommendation
        
        Args:
            document_id: Document to evaluate
        
        Returns:
            Confidence score (0-1)
        """
        confidence = 0.0
        
        # Check access frequency
        access_count = sum(1 for a in self.access_history 
                          if a['document_id'] == document_id)
        frequency_score = min(1.0, access_count / 10)
        confidence += frequency_score * 0.3
        
        # Check transition probability
        max_transition_prob = 0.0
        for src, transitions in self.transition_matrix.items():
            if document_id in transitions:
                max_transition_prob = max(max_transition_prob, 
                                         transitions[document_id])
        confidence += max_transition_prob * 0.4
        
        # Check graph connectivity
        connections = len(self.context_graph.get(document_id, set()))
        connectivity_score = min(1.0, connections / 5)
        confidence += connectivity_score * 0.3
        
        return confidence
    
    def optimize_preloading_strategy(self) -> Dict:
        """
        Optimize preloading strategy based on performance
        """
        if not self.prediction_accuracy:
            return {'status': 'insufficient_data'}
        
        current_accuracy = np.mean(self.prediction_accuracy)
        cache_ratio = self.cache_hits / max(1, self.cache_hits + self.cache_misses)
        
        recommendations = []
        
        if current_accuracy < 0.5:
            recommendations.append("Increase prediction context window")
            recommendations.append("Consider more features in prediction")
        
        if cache_ratio < 0.7:
            recommendations.append("Increase cache size")
            recommendations.append("Adjust cache expiry time")
        
        # Analyze prediction weights
        optimal_weights = self._optimize_prediction_weights()
        
        return {
            'current_accuracy': current_accuracy,
            'cache_hit_ratio': cache_ratio,
            'recommendations': recommendations,
            'optimal_weights': optimal_weights,
            'total_predictions': len(self.prediction_accuracy),
            'cache_size': len(self.preloaded_contexts)
        }
    
    def _optimize_prediction_weights(self) -> Dict[str, float]:
        """Optimize prediction component weights"""
        # Simple optimization based on component performance
        # In real implementation, would use more sophisticated optimization
        
        weights = {
            'transition': 0.4,
            'query': 0.3,
            'temporal': 0.2,
            'graph': 0.1
        }
        
        # Adjust based on cache performance
        if self.cache_hits > self.cache_misses * 2:
            # Current weights working well
            pass
        else:
            # Emphasize transition and query patterns
            weights['transition'] = 0.5
            weights['query'] = 0.35
            weights['temporal'] = 0.1
            weights['graph'] = 0.05
        
        return weights
    
    def save_patterns(self) -> None:
        """Save learned patterns to disk"""
        pattern_file = os.path.join(self.cache_dir, 'access_patterns.pkl')
        
        try:
            with open(pattern_file, 'wb') as f:
                pickle.dump({
                    'access_history': list(self.access_history),
                    'access_sequences': dict(self.access_sequences),
                    'co_occurrence': dict(self.co_occurrence),
                    'transition_matrix': self.transition_matrix,
                    'temporal_patterns': dict(self.temporal_patterns),
                    'query_patterns': {k: list(v) for k, v in self.query_patterns.items()},
                    'context_graph': {k: list(v) for k, v in self.context_graph.items()},
                    'timestamp': time.time()
                }, f)
            
        except Exception as e:
            print(f"❌ Failed to save patterns: {e}")
    
    def load_patterns(self) -> None:
        """Load learned patterns from disk"""
        pattern_file = os.path.join(self.cache_dir, 'access_patterns.pkl')
        
        if os.path.exists(pattern_file):
            try:
                with open(pattern_file, 'rb') as f:
                    data = pickle.load(f)
                    
                    self.access_history = deque(data.get('access_history', []), maxlen=1000)
                    self.access_sequences = defaultdict(list, data.get('access_sequences', {}))
                    self.co_occurrence = defaultdict(lambda: defaultdict(int))
                    for src, dests in data.get('co_occurrence', {}).items():
                        for dst, count in dests.items():
                            self.co_occurrence[src][dst] = count
                    
                    self.transition_matrix = data.get('transition_matrix', {})
                    self.temporal_patterns = defaultdict(list, data.get('temporal_patterns', {}))
                    
                    query_patterns = data.get('query_patterns', {})
                    self.query_patterns = defaultdict(set)
                    for k, v in query_patterns.items():
                        self.query_patterns[k] = set(v)
                    
                    context_graph = data.get('context_graph', {})
                    self.context_graph = defaultdict(set)
                    for k, v in context_graph.items():
                        self.context_graph[k] = set(v)
                    
                print(f"✅ Loaded predictive patterns with {len(self.access_history)} access records")
                
            except Exception as e:
                print(f"❌ Failed to load patterns: {e}")