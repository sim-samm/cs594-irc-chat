# Messages: type definitions and validation
from typing import Dict, Any

# Message Construction Functions
def welcome_message(username: str, message: str = "Connected to IRC server") -> Dict[str, Any]:
    """
    Create a welcome message for successful handshake.
    
    Args:
        username: The authenticated username
        message: Optional welcome message text
        
    Returns:
        Welcome message dictionary
    """
    return {
        "type": "welcome",
        "username": username,
        "message": message
    }


def error_message(code: str, message: str) -> Dict[str, Any]:
    """
    Create an error message.
    
    Args:
        code: Error code string
        message: Human-readable error message
        
    Returns:
        Error message dictionary
    """
    return {
        "type": "error",
        "code": code,
        "message": message
    }


def protocol_error(message: str = "Protocol violation") -> Dict[str, Any]:
    """
    Create a PROTOCOL_ERROR message.
    
    Args:
        message: Error message text
        
    Returns:
        PROTOCOL_ERROR message dictionary
    """
    return error_message("PROTOCOL_ERROR", message)


def name_taken_error(username: str) -> Dict[str, Any]:
    """
    Create a NAME_TAKEN error message.
    
    Args:
        username: The username that is already taken
        
    Returns:
        NAME_TAKEN error message dictionary
    """
    return error_message(
        "NAME_TAKEN",
        f"Username '{username}' is already in use"
    )


def invalid_name_error(username: str) -> Dict[str, Any]:
    """
    Create an INVALID_NAME error message.
    
    Args:
        username: The invalid username
        
    Returns:
        INVALID_NAME error message dictionary
    """
    return error_message(
        "INVALID_NAME",
        f"Username '{username}' violates naming constraints"
    )