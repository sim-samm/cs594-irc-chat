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
        "type": "room_list",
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

def not_in_room_error(room: str) -> Dict[str, Any]:
    """
    Create a NOT_IN_ROOM error message.
    
    Args:
        room: The room name the client is not in
        
    Returns:
        NOT_IN_ROOM error message dictionary
    """
    return error_message(
        "NOT_IN_ROOM",
        f"You are not a member of room '{room}'"
    )


def invalid_message_error(message: str = "Message content exceeds maximum length") -> Dict[str, Any]:
    """
    Create an INVALID_MESSAGE error message.
    
    Args:
        message: Error message text
        
    Returns:
        INVALID_MESSAGE error message dictionary
    """
    return error_message("INVALID_MESSAGE", message)


def room_message(room: str, from_username: str, message_content: str, timestamp: int) -> Dict[str, Any]:
    """
    Create a relayed room message with augmented fields.
    
    Args:
        room: The room name
        from_username: The sender's username
        message_content: The message content
        timestamp: Unix timestamp (seconds since epoch)
        
    Returns:
        Relayed message dictionary
    """
    return {
        "type": "message",
        "room": room,
        "from": from_username,
        "message": message_content,
        "timestamp": timestamp
    }


def left_message(room: str) -> Dict[str, Any]:
    """
    Create a left room message for successful room leave.
    
    Args:
        room: The room name that was left
        
    Returns:
        Left room message dictionary
    """
    return {
        "type": "left",
        "room": room
    } 

def user_list_message(room: str, users: List[str]) -> Dict[str, Any]:
    """
    Create a user_list response message.
    
    Args:
        room: The room name
        users: List of usernames in the room
        
    Returns:
        User list message dictionary
    """
    return {
        "type": "user_list",
        "room": room,
        "users": users
    }


def goodbye_message() -> Dict[str, Any]:
    """
    Create a goodbye message for graceful client disconnection.
    
    Returns:
        Goodbye message dictionary
    """
    return {
        "type": "goodbye"
    }