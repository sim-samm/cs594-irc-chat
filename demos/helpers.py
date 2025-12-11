"""
Helper functions for demo scripts
"""
from typing import List, Dict, Any, Optional


def print_messages(messages: List[Dict[str, Any]], prefix: Optional[str] = None) -> None:
    """
    Prints all received messages.
    
    Args:
        messages: List of messages
        prefix: Optional prefix to add before "received"
    """
    if prefix:
        print(f"   {prefix} received {len(messages)} message(s):")
    else:
        print(f"   Received {len(messages)} message(s):")
    for msg in messages:
        print(f"     {msg}")
