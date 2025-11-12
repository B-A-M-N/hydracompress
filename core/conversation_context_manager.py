import re
"""
Conversation Context Manager for HydraCompress
Manages conversation context without re-compression to preserve data integrity
"""

import hashlib
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from collections import deque
import time

@dataclass
class ConversationTurn:
    """Single turn in conversation"""
    turn_id: str
    role: str  # "user" or "assistant"
    content: str
    timestamp: float
    metadata: Dict[str, Any]
    is_compressed: bool = False  # Track if content was ever compressed
    original_content: Optional[str] = None  # Preserve original if compressed

class ConversationContextManager:
    """
    Manages conversation context with explicit non-recompression policy
    Similar to how Claude references conversation points but preserves integrity
    """
    
    def __init__(self, 
                 max_turns: int = 20,
                 max_content_length: int = 5000,
                 preserve_user_messages: bool = True):
        
        self.max_turns = max_turns
        self.max_content_length = max_content_length
        self.preserve_user_messages = preserve_user_messages
        
        # Conversation storage - deque for automatic size management
        self.conversation_history = deque(maxlen=max_turns)
        
        # Reference index for quick lookups
        self.turn_index = {}
        
        # Integrity checksums to verify no re-compression
        self.integrity_checksums = {}
        
    def add_turn(self, 
                 role: str, 
                 content: str,
                 metadata: Optional[Dict] = None) -> str:
        """
        Add a conversation turn with integrity preservation
        
        Args:
            role: "user" or "assistant"
            content: The message content
            metadata: Optional metadata about the turn
        
        Returns:
            Turn ID for reference
        """
        # Generate turn ID
        turn_id = self.generate_turn_id(role, content)
        
        # Check if content appears to be compressed
        is_compressed = self.detect_compression(content)
        
        # Create turn object
        turn = ConversationTurn(
            turn_id=turn_id,
            role=role,
            content=content,
            timestamp=time.time(),
            metadata=metadata or {},
            is_compressed=is_compressed,
            original_content=content if is_compressed else None
        )
        
        # Store with integrity checksum
        content_checksum = hashlib.sha256(content.encode()).hexdigest()
        self.integrity_checksums[turn_id] = content_checksum
        
        # Add to history
        self.conversation_history.append(turn)
        self.turn_index[turn_id] = turn
        
        return turn_id
    
    def get_context_for_model(self, 
                             num_recent_turns: Optional[int] = None,
                             include_system_context: bool = True) -> str:
        """
        Get conversation context formatted for model consumption
        NEVER re-compresses already seen content
        
        Args:
            num_recent_turns: Number of recent turns to include (None = all)
            include_system_context: Whether to include system context markers
        
        Returns:
            Formatted context string with integrity preserved
        """
        if not self.conversation_history:
            return ""
        
        context_parts = []
        
        # Add system context marker if requested
        if include_system_context:
            context_parts.append("=== CONVERSATION CONTEXT (PRESERVED - NEVER RE-COMPRESSED) ===")
            context_parts.append("Note: Previous conversation points are referenced below with full integrity preserved.")
            context_parts.append("")
        
        # Determine how many turns to include
        turns_to_include = list(self.conversation_history)
        if num_recent_turns:
            turns_to_include = turns_to_include[-num_recent_turns:]
        
        # Format each turn with integrity preservation
        for i, turn in enumerate(turns_to_include, 1):
            # Verify integrity - ensure content hasn't been modified
            if not self.verify_integrity(turn):
                # Log warning but continue with marked content
                context_parts.append(f"[INTEGRITY WARNING: Turn {turn.turn_id} may have been modified]")
            
            # Format turn header
            turn_marker = f"[Turn {i}/{len(turns_to_include)}]"
            
            if turn.role == "user":
                # User messages get full preservation if configured
                if self.preserve_user_messages:
                    context_parts.append(f"{turn_marker} User said:")
                    context_parts.append(self.format_preserved_content(turn.content, turn.is_compressed))
                else:
                    # Even when not fully preserving, keep key parts
                    context_parts.append(f"{turn_marker} User said:")
                    context_parts.append(self.format_summarized_content(turn.content))
                    
            else:  # assistant
                # Assistant responses - preserve key information
                context_parts.append(f"{turn_marker} Assistant responded:")
                
                # If this was a code generation, preserve the code
                if "```" in turn.content:
                    context_parts.append(self.preserve_code_blocks(turn.content))
                else:
                    context_parts.append(self.format_summarized_content(turn.content))
            
            context_parts.append("")  # Add spacing
        
        # Add context closure
        if include_system_context:
            context_parts.append("=== END CONVERSATION CONTEXT ===")
            context_parts.append("")
        
        return "\n".join(context_parts)
    
    def format_preserved_content(self, content: str, is_compressed: bool) -> str:
        """
        Format content for preservation without re-compression
        
        Args:
            content: The content to format
            is_compressed: Whether content is already compressed
        
        Returns:
            Formatted content with preservation markers
        """
        if is_compressed:
            # Mark as already compressed - DO NOT re-compress
            return f"[ALREADY COMPRESSED - PRESERVED AS-IS]\n{content}"
        
        # For non-compressed content, preserve fully up to limit
        if len(content) <= self.max_content_length:
            return content
        
        # If too long, preserve start and end with explicit marker
        preserved_start = content[:self.max_content_length // 2]
        preserved_end = content[-(self.max_content_length // 2):]
        
        return (f"{preserved_start}\n"
               f"[... {len(content) - self.max_content_length} chars omitted for length ...]\n"
               f"{preserved_end}")
    
    def format_summarized_content(self, content: str) -> str:
        """
        Create a summary of content without compression
        Preserves key information and structure
        """
        if len(content) <= 500:
            return content
        
        # Extract key parts
        lines = content.split('\n')
        
        # Keep first few and last few lines
        if len(lines) > 10:
            summary_lines = lines[:3] + ["[...]"] + lines[-3:]
            return '\n'.join(summary_lines)
        
        # For shorter content, just truncate with markers
        return content[:250] + f" [...{len(content)-500} more chars...] " + content[-250:]
    
    def preserve_code_blocks(self, content: str) -> str:
        """
        Preserve code blocks completely without compression
        """
        import re
        
        # Find all code blocks
        code_blocks = re.findall(r'```[\s\S]*?```', content)
        
        if not code_blocks:
            return self.format_summarized_content(content)
        
        # Preserve all code blocks
        preserved_parts = []
        
        # Add leading context if any
        first_code_pos = content.find('```')
        if first_code_pos > 0:
            preamble = content[:first_code_pos].strip()
            if preamble:
                preserved_parts.append(preamble[:200] + "..." if len(preamble) > 200 else preamble)
        
        # Add all code blocks
        for block in code_blocks:
            preserved_parts.append("[CODE BLOCK PRESERVED]")
            preserved_parts.append(block)
        
        # Add trailing context if any
        last_code_end = content.rfind('```') + 3
        if last_code_end < len(content):
            postamble = content[last_code_end:].strip()
            if postamble:
                preserved_parts.append(postamble[:200] + "..." if len(postamble) > 200 else postamble)
        
        return '\n'.join(preserved_parts)
    
    def verify_integrity(self, turn: ConversationTurn) -> bool:
        """
        Verify that a turn's content hasn't been modified
        
        Args:
            turn: The conversation turn to verify
        
        Returns:
            True if integrity is preserved, False if modified
        """
        if turn.turn_id not in self.integrity_checksums:
            return False
        
        current_checksum = hashlib.sha256(turn.content.encode()).hexdigest()
        original_checksum = self.integrity_checksums[turn.turn_id]
        
        return current_checksum == original_checksum
    
    def detect_compression(self, content: str) -> bool:
        """
        Detect if content appears to be compressed
        
        Args:
            content: Content to check
        
        Returns:
            True if content appears compressed
        """
        compression_indicators = [
            '@compressed:', '@pattern:', '@ref:',
            '[COMPRESSED', 'α', 'β', 'γ',  # Greek letter tokens
            '[[PROTECT', '@func:', '@class:', '@import:'
        ]
        
        return any(indicator in content for indicator in compression_indicators)
    
    def generate_turn_id(self, role: str, content: str) -> str:
        """Generate unique turn ID"""
        timestamp = str(time.time())
        content_sample = content[:100]
        
        id_string = f"{role}_{timestamp}_{content_sample}"
        return hashlib.md5(id_string.encode()).hexdigest()[:12]
    
    def get_turn_by_id(self, turn_id: str) -> Optional[ConversationTurn]:
        """Get a specific turn by ID"""
        return self.turn_index.get(turn_id)
    
    def get_recent_turns(self, n: int = 5) -> List[ConversationTurn]:
        """Get the n most recent turns"""
        return list(self.conversation_history)[-n:]
    
    def create_reference_context(self, 
                                turn_ids: List[str],
                                reference_type: str = "explicit") -> str:
        """
        Create reference context for specific turns
        Similar to how Claude references specific earlier points
        
        Args:
            turn_ids: List of turn IDs to reference
            reference_type: "explicit" or "summary"
        
        Returns:
            Reference context string
        """
        references = []
        
        for turn_id in turn_ids:
            turn = self.turn_index.get(turn_id)
            if not turn:
                continue
            
            if reference_type == "explicit":
                # Full reference with integrity
                ref = f"[Referencing earlier point from {turn.role}]:\n"
                ref += self.format_preserved_content(turn.content, turn.is_compressed)
                references.append(ref)
            else:
                # Summary reference
                ref = f"[As discussed earlier when {turn.role} mentioned]:\n"
                ref += self.format_summarized_content(turn.content)
                references.append(ref)
        
        return "\n\n".join(references)
    
    def export_for_storage(self) -> Dict:
        """
        Export conversation for storage with integrity preservation
        """
        return {
            'turns': [
                {
                    'turn_id': turn.turn_id,
                    'role': turn.role,
                    'content': turn.content,
                    'timestamp': turn.timestamp,
                    'metadata': turn.metadata,
                    'is_compressed': turn.is_compressed,
                    'checksum': self.integrity_checksums.get(turn.turn_id)
                }
                for turn in self.conversation_history
            ],
            'config': {
                'max_turns': self.max_turns,
                'max_content_length': self.max_content_length,
                'preserve_user_messages': self.preserve_user_messages
            }
        }
    
    def import_from_storage(self, data: Dict):
        """
        Import conversation from storage with integrity verification
        """
        # Clear current state
        self.conversation_history.clear()
        self.turn_index.clear()
        self.integrity_checksums.clear()
        
        # Import configuration
        config = data.get('config', {})
        self.max_turns = config.get('max_turns', self.max_turns)
        self.max_content_length = config.get('max_content_length', self.max_content_length)
        self.preserve_user_messages = config.get('preserve_user_messages', self.preserve_user_messages)
        
        # Import turns with integrity verification
        for turn_data in data.get('turns', []):
            # Verify checksum if provided
            if 'checksum' in turn_data:
                actual_checksum = hashlib.sha256(turn_data['content'].encode()).hexdigest()
                if actual_checksum != turn_data['checksum']:
                    print(f"Warning: Integrity check failed for turn {turn_data['turn_id']}")
            
            # Recreate turn
            turn = ConversationTurn(
                turn_id=turn_data['turn_id'],
                role=turn_data['role'],
                content=turn_data['content'],
                timestamp=turn_data['timestamp'],
                metadata=turn_data.get('metadata', {}),
                is_compressed=turn_data.get('is_compressed', False),
                original_content=turn_data.get('original_content')
            )
            
            self.conversation_history.append(turn)
            self.turn_index[turn.turn_id] = turn
            self.integrity_checksums[turn.turn_id] = turn_data.get(
                'checksum',
                hashlib.sha256(turn.content.encode()).hexdigest()
            )