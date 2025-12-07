import re
import logging
from typing import Optional
from protocol.connection import Connection
from protocol.messages import (
    welcome_message,
    protocol_error,
    name_taken_error,
    invalid_name_error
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


def perform_handshake(
    conn: Connection,
    message: dict,
    logger: logging.Logger
) -> tuple[bool, Optional[str]]:
    """
    Perform the handshake validation with a client.
    Validates message format and username format only.
    Uniqueness checking and registration are handled by the server.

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
            conn.send(invalid_name_error(username))
        except Exception:
            pass  # ignore errors on send
        return (False, None)

    # Username format is valid - return it for server to check uniqueness and register
    # Welcome message will be sent by server after successful registration
    return (True, username)

