import socket
from typing import Dict, Any, Optional
from protocol.connection import Connection

class Client:
    """
    Client for sending and receiving JSON-TCP messages

    Specifications:
    - Port: 54321 for TCP sending and receiving
    - Message Format: JSON
    """

    def __init__(self, host: str = 'localhost', port: int = 54321):
        """
        Args:
            host: The server host address
            port: The server port
        """
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # the socket
        self.sock.connect((host, port)) # connect to server
        self.sock.settimeout(0.5)  # Add timeout to prevent blocking indefinitely
        self.conn = Connection(self.sock) # the connection for messaging

    def send(self, message: Dict[str, Any]) -> None:
        """
        Sends a message to the server.

        Args:
            message: The JSON message to send
        """
        self.conn.send(message)

    def receive(self) -> Dict[str, Any]:
        """
        Receives a message from the server.

        Returns:
            The JSON message received
        """
        return self.conn.receive()

    def close(self) -> None:
        """
        Closes the connection to the server.
        """
        try:
            self.conn.close()
        except Exception:
            pass # ignore errors on close

        try:
            self.sock.close()
        except Exception:
            pass # ignore errors on close

    def __enter__(self):
        """Context manager support for 'with' pattern"""
        return self

    def __exit__(self, *args):
        """Context manager support for cleanup"""
        self.close()
        return False