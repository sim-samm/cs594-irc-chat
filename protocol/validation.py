import re
import logging
from typing import Optional
from protocol.connection import Connection
from protocol.messages import (
    protocol_error,
    invalid_name_error,
    invalid_message_error
)


def validate_username(username: str) -> bool:
    """
    Validate a username.

    Args:
        username: The username to validate

    Returns:
        True if the username format is valid, False otherwise
    """
    # Check if username is provided
    if not username:
        return False
    # Must be between 1 and 30 characters
    if not 1 <= len(username) <= 30:
        return False
    # No leading or trailing whitespace
    if username != username.strip():
        return False
    # Check pattern: alphanumeric with underscores and hyphens
    pattern = r'^[a-zA-Z0-9_-]+$'
    if not re.match(pattern, username):
        return False
    # Username format is valid (uniqueness checked separately)
    return True

def validate_room_name(room_name: str) -> bool:
    """
    Validate a room name.
    
    Args:
        room_name: The room name
    Returns:
        True if the room name is valid, False otherwise
    """
    # Check if room name is provided
    if not room_name:
        return False
    # Must be between 1 and 30 characters
    if not 1 <= len(room_name) <= 30:
        return False
    # No leading or trailing whitespace
    if room_name != room_name.strip():
        return False
    # Check pattern: alphanumeric with underscores and hyphens
    pattern = r'^[a-zA-Z0-9_-]+$'
    if not re.match(pattern, room_name):
        return False
    # Room name format is valid
    return True


def validate_hello_message(
    conn: Connection,
    message: dict,
    logger: logging.Logger
) -> tuple[bool, Optional[str]]:
    """
    Validate a hello message from a client.

    Args:
        conn: The connection to the client
        message: The hello message from the client
        logger: Logger instance 

    Returns:
        tuple (True, username) on success, (False, None) on failure
    """
    # Check if message is a hello message
    if message.get("type") != "hello":
        try:
            conn.send(protocol_error("expected 'hello' message"))
        except Exception:
            pass  # ignore errors on send
        logger.warning(f"Client sent invalid hello message: {message}")
        return (False, None)

    # Check for username
    if "username" not in message:
        try:
            conn.send(protocol_error("missing 'username' field in hello message"))
        except Exception:
            pass  # ignore errors on send
        return (False, None)

    username = message["username"]

    # Validate username format
    if not validate_username(username):
        try:
            conn.send(invalid_name_error(username, "username"))
        except Exception:
            pass  # ignore errors on send
        return (False, None)

    # Username format is valid 
    return (True, username)

def validate_message_content(message_content: str, conn: Connection) -> bool:
    """
    Validate message content length.
    
    Args:
        message_content: The message content to validate
        
    Returns:
        True if message content is valid, False otherwise
    """
    if not isinstance(message_content, str):
        try:
            conn.send(protocol_error("message content must be a string"))
        except Exception:
            pass
        return False

    # Maximum length is 2000 characters
    if len(message_content) > 2000:
        try:
            conn.send(invalid_message_error("message content exceeds maximum length"))
        except Exception:
            pass
        return False
    return True

def validate_message_format(message: dict, conn: Connection) -> bool:
    """
    Validate message format.
    
    Args:
        message: The message to validate
        
    Returns:
        True if message format is valid, False otherwise
    """
    # Check if room is provided
    if "room" not in message:
        try:
            conn.send(protocol_error("missing 'room' field in send message"))
        except Exception:
            pass
        return False
    # Check if message is provided
    if "message" not in message:
        try:
            conn.send(protocol_error("missing 'message' field in send message"))
        except Exception:
            pass
        return False
    return True

def validate_leave_message(message: dict, conn: Connection) -> bool:
    """
    Validate leave message format.
    
    Args:
        message: The leave message to validate
        
    Returns:
        True if leave message format is valid, False otherwise
    """
    # Check if room is provided
    if "room" not in message:
        try:
            conn.send(protocol_error("missing 'room' field in leave message"))
        except Exception:
            pass
        return False
    
    room = message["room"]
    if not validate_room_name(room):
        try:
            conn.send(invalid_name_error(room, "room"))
        except Exception:
            pass
        return False
    return True


def validate_list_users_message(message: dict, conn: Connection) -> bool:
    """
    Validate a list users message.
    
    Args:
        message: The list users message to validate
        conn: The connection to the client
    Returns:
        True if the list users message is valid, False otherwise
    """
    if "room" not in message:
        try:
            conn.send(protocol_error("missing 'room' field in list users message"))
        except Exception:
            pass
        return False
    return True