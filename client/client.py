import socket
import time
from typing import Dict, Any, Optional, List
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
        self.sock.settimeout(0.5)  # timeout to prevent blocking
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
    
    def collect_messages(self, timeout: float = 1.0) -> List[Dict[str, Any]]:
        """
        Collects messages from the server.

        Args:
            timeout: The timeout in seconds

        Returns:
            A list of messages received
        """
        original_timeout = self.sock.gettimeout() # save original timeout
        self.sock.settimeout(0.1) # short timout per receive

        # Collect messages
        messages = []
        start_time = time.time() 
        while (time.time() - start_time) < timeout:
            try:
                messages.append(self.receive())
            except (socket.timeout, OSError):
                # Timeout or socket error (timeout from file.readline raises OSError)
                break # no more messages available
            except ConnectionError:
                break # connection closed
        
        # Restore original timeout
        self.sock.settimeout(original_timeout)
        return messages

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
