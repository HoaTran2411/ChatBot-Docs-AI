import json
import os
from datetime import datetime
from typing import List, Optional, Dict
from pathlib import Path
import uuid

from ..models.chat_models import ChatMessage, ChatSession, ChatHistory
from ..utils.file_utils import get_data_dir

class ChatSessionService:
    def __init__(self):
        self.data_dir = get_data_dir()
        self.sessions_file = os.path.join(self.data_dir, "chat_sessions.json")
        self.messages_file = os.path.join(self.data_dir, "chat_messages.json")
        
        # Ensure data directory exists
        Path(self.data_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize storage
        self._init_storage()
    
    def _init_storage(self):
        """Initialize storage files if they don't exist"""
        if not os.path.exists(self.sessions_file):
            self._save_sessions({})
        
        if not os.path.exists(self.messages_file):
            self._save_messages({})
    
    def _load_sessions(self) -> Dict:
        """Load sessions from file"""
        try:
            with open(self.sessions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert string timestamps back to datetime
                for session_id, session_data in data.items():
                    session_data['created_at'] = datetime.fromisoformat(session_data['created_at'])
                    session_data['updated_at'] = datetime.fromisoformat(session_data['updated_at'])
                return data
        except Exception as e:
            print(f"❌ Error loading sessions: {e}")
            return {}
    
    def _save_sessions(self, sessions: Dict):
        """Save sessions to file"""
        try:
            # Convert datetime to string for JSON serialization
            serializable_sessions = {}
            for session_id, session_data in sessions.items():
                serializable_sessions[session_id] = {
                    **session_data,
                    'created_at': session_data['created_at'].isoformat(),
                    'updated_at': session_data['updated_at'].isoformat()
                }
            
            with open(self.sessions_file, 'w', encoding='utf-8') as f:
                json.dump(serializable_sessions, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Error saving sessions: {e}")
    
    def _load_messages(self) -> Dict:
        """Load messages from file"""
        try:
            with open(self.messages_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert string timestamps back to datetime
                for session_id, messages in data.items():
                    for message in messages:
                        message['timestamp'] = datetime.fromisoformat(message['timestamp'])
                return data
        except Exception as e:
            print(f"❌ Error loading messages: {e}")
            return {}
    
    def _save_messages(self, messages: Dict):
        """Save messages to file"""
        try:
            # Convert datetime to string for JSON serialization
            serializable_messages = {}
            for session_id, session_messages in messages.items():
                serializable_messages[session_id] = []
                for message in session_messages:
                    serializable_messages[session_id].append({
                        **message,
                        'timestamp': message['timestamp'].isoformat()
                    })
            
            with open(self.messages_file, 'w', encoding='utf-8') as f:
                json.dump(serializable_messages, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Error saving messages: {e}")
    
    def create_session(self, user_id: str, title: Optional[str] = None) -> ChatSession:
        """Create a new chat session"""
        session_id = str(uuid.uuid4())
        now = datetime.now()
        
        session = ChatSession(
            id=session_id,
            user_id=user_id,
            created_at=now,
            updated_at=now,
            title=title or f"Chat session {now.strftime('%Y-%m-%d %H:%M')}",
            message_count=0,
            is_active=True
        )
        
        # Save to storage
        sessions = self._load_sessions()
        sessions[session_id] = session.dict()
        self._save_sessions(sessions)
        
        # Initialize empty messages for this session
        messages = self._load_messages()
        messages[session_id] = []
        self._save_messages(messages)
        
        print(f"✅ Created new chat session: {session_id} for user: {user_id}")
        return session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get a chat session by ID"""
        sessions = self._load_sessions()
        session_data = sessions.get(session_id)
        if session_data:
            return ChatSession(**session_data)
        return None
    
    def get_user_sessions(self, user_id: str) -> List[ChatSession]:
        """Get all sessions for a user"""
        sessions = self._load_sessions()
        user_sessions = []
        
        for session_data in sessions.values():
            if session_data['user_id'] == user_id:
                user_sessions.append(ChatSession(**session_data))
        
        # Sort by updated_at (newest first)
        user_sessions.sort(key=lambda x: x.updated_at, reverse=True)
        return user_sessions
    
    def add_message(self, session_id: str, user_id: str, message: str, response: str, metadata: Optional[dict] = None) -> ChatMessage:
        """Add a message to a session"""
        now = datetime.now()
        
        chat_message = ChatMessage(
            id=str(uuid.uuid4()),
            session_id=session_id,
            user_id=user_id,
            message=message,
            response=response,
            timestamp=now,
            message_type="user",
            metadata=metadata or {}
        )
        
        # Save message
        messages = self._load_messages()
        if session_id not in messages:
            messages[session_id] = []
        
        messages[session_id].append(chat_message.dict())
        self._save_messages(messages)
        
        # Update session
        sessions = self._load_sessions()
        if session_id in sessions:
            sessions[session_id]['message_count'] += 1
            sessions[session_id]['updated_at'] = now
            self._save_sessions(sessions)
        
        print(f"✅ Added message to session: {session_id}")
        return chat_message
    
    def get_session_history(self, session_id: str, limit: int = 10) -> List[ChatMessage]:
        """Get message history for a session"""
        messages = self._load_messages()
        session_messages = messages.get(session_id, [])
        
        # Sort by timestamp (oldest first) and limit
        session_messages.sort(key=lambda x: x['timestamp'])
        recent_messages = session_messages[-limit:] if limit > 0 else session_messages
        
        return [ChatMessage(**msg) for msg in recent_messages]
    
    def get_session_context(self, session_id: str, limit: int = 5) -> str:
        """Get conversation context for a session (last N exchanges)"""
        messages = self.get_session_history(session_id, limit * 2)  # Get more messages to pair them
        
        if not messages:
            return ""
        
        context_parts = []
        for i in range(0, len(messages), 2):
            if i + 1 < len(messages):
                user_msg = messages[i]
                ai_msg = messages[i + 1]
                context_parts.append(f"User: {user_msg.message}")
                context_parts.append(f"AI: {ai_msg.response}")
            else:
                # Handle odd number of messages
                context_parts.append(f"User: {messages[i].message}")
        
        return "\n\n".join(context_parts)
    
    def generate_session_summary(self, session_id: str) -> str:
        """Generate a summary of the session"""
        messages = self.get_session_history(session_id, 20)  # Get more messages for summary
        
        if not messages:
            return "Không có tin nhắn nào trong session này."
        
        # Extract key topics from messages
        topics = []
        for msg in messages:
            if msg.message_type == "user":
                # Simple topic extraction (first few words)
                words = msg.message.split()[:5]
                topic = " ".join(words)
                if len(topic) > 10:
                    topics.append(topic)
        
        if not topics:
            return f"Session có {len(messages)} tin nhắn."
        
        # Create summary
        unique_topics = list(set(topics))[:3]  # Top 3 unique topics
        summary = f"Session có {len(messages)} tin nhắn. Các chủ đề chính: {', '.join(unique_topics)}"
        
        return summary
    
    def delete_session(self, session_id: str, user_id: str) -> bool:
        """Delete a session and all its messages"""
        sessions = self._load_sessions()
        session_data = sessions.get(session_id)
        
        if not session_data or session_data['user_id'] != user_id:
            return False
        
        # Delete session
        del sessions[session_id]
        self._save_sessions(sessions)
        
        # Delete messages
        messages = self._load_messages()
        if session_id in messages:
            del messages[session_id]
            self._save_messages(messages)
        
        print(f"✅ Deleted session: {session_id}")
        return True
    
    def get_stats(self) -> Dict:
        """Get chat session statistics"""
        sessions = self._load_sessions()
        messages = self._load_messages()
        
        total_sessions = len(sessions)
        total_messages = sum(len(msgs) for msgs in messages.values())
        active_sessions = sum(1 for s in sessions.values() if s['is_active'])
        
        return {
            "total_sessions": total_sessions,
            "total_messages": total_messages,
            "active_sessions": active_sessions,
            "storage_size_mb": self._get_storage_size()
        }
    
    def _get_storage_size(self) -> float:
        """Get storage size in MB"""
        try:
            sessions_size = os.path.getsize(self.sessions_file) if os.path.exists(self.sessions_file) else 0
            messages_size = os.path.getsize(self.messages_file) if os.path.exists(self.messages_file) else 0
            total_bytes = sessions_size + messages_size
            return round(total_bytes / (1024 * 1024), 2)
        except Exception:
            return 0.0

# Global instance
chat_session_service = ChatSessionService()
