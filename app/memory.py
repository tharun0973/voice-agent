"""Simple in-memory store for user conversations."""

from collections import defaultdict
from typing import List, Dict

Message = Dict[str, str]


class ConversationMemory:
    def __init__(self) -> None:
        self._store: Dict[str, List[Message]] = defaultdict(list)

    def get(self, session_id: str) -> List[Message]:
        return self._store[session_id]

    def add_user_message(self, session_id: str, content: str) -> None:
        self._store[session_id].append({"role": "user", "content": content})

    def add_assistant_message(self, session_id: str, content: str) -> None:
        self._store[session_id].append({"role": "assistant", "content": content})

    def clear(self, session_id: str) -> None:
        if session_id in self._store:
            del self._store[session_id]


memory = ConversationMemory()
