# Messages: type definitions and validation
from typing import Dict, Any, List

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


def invalid_name_error(name: str, name_type: str = "name") -> Dict[str, Any]:
    """
    Create an INVALID_NAME error message.
    
    Args:
        name: The invalid name 
        name_type: Type of name 
        
    Returns:
        INVALID_NAME error message dictionary
    """
    return error_message(
        "INVALID_NAME",
        f"{name_type.capitalize()} '{name}' violates naming constraints"
    )



def joined_message(room: str, users: List[str]) -> Dict[str, Any]:
    """
    Create a joined message for successful room join.
    
    Args:
        room: The room name
        users: List of usernames in the room
        
    Returns:
        Joined message dictionary
    """
    return {
        "type": "joined",
        "room": room,
        "users": users
    }


def user_joined_message(room: str, username: str, users: List[str]) -> Dict[str, Any]:
    """
    Create a user_joined broadcast message.
    
    Args:
        room: The room name
        username: The username that joined
        users: List of usernames in the room after join
        
    Returns:
        User joined message dictionary
    """
    return {
        "type": "user_joined",
        "room": room,
        "username": username,
        "users": users
    }


def list_rooms_message(rooms: List[str]) -> Dict[str, Any]:
    """
    Create a list_rooms response message.
    
    Args:
        rooms: List of room names
        
    Returns:
        List rooms message dictionary
    """
    return {
        "type": "list_rooms",
        "rooms": rooms
    }

def user_left_message(room: str, username: str, users: List[str]) -> Dict[str, Any]:
    """
    Create a user_left broadcast message.
    
    Args:
        room: The room name
        username: The username that left
        users: List of usernames in the room after leave
    """
    return {
        "type": "user_left",
        "room": room,
        "username": username,
        "users": users
    }