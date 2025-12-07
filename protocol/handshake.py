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
    registered_users: set[str],
    logger: logging.Logger
) -> tuple[bool, Optional[str]]:
    """
    Perform the handshake with a client.

    Args:
        conn: The connection to the client
        message: The hello message from the client
        registered_users: Set of existing usernames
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

    # Check if username is unique
    if username in registered_users:
        try:
            conn.send(name_taken_error(username))
        except Exception:
            pass  # ignore errors on send
        return (False, None)

    # Send welcome message
    try:
        conn.send(welcome_message(username))
        logger.info(f"Client authenticated as {username}")
        return (True, username)
    except Exception as e:
        logger.error(f"Failed to send welcome message: {e}")
        return (False, None)

