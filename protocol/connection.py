import json
import socket
from typing import Dict, Any, Optional

class Connection:
    """
    Connection for sending and receiving JSON-TCP messages

    Protocol:
    - Framing: newline-delimited
    - Encoding: UTF-8
    - Format: JSON
    """

    def __init__(self, sock: socket.socket):
        """
        Args:
            sock: The connected socket
        """
        self.sock = sock # the connected socket
        self.file = sock.makefile(mode="r", encoding="utf-8") # buffer for reuse
        self._closed = False # flag to manage buffer


    def send(self, message: Dict[str, Any]) -> None:
        """
        Sends a JSON message to the server.

        Args:
            message: The JSON message to send
        
        Raises:
            ConnectionError: If connection is closed
        """
        if self._closed:
            raise ConnectionError("Unable to send on closed connection")

        # Serilize JSON and add newline
        message_string = json.dumps(message) + "\n"
        # Econde message as UTF-8
        encoded_message = message_string.encode("utf-8")
        # Send message over socket
        self.sock.sendall(encoded_message)


    def receive(self) -> Optional[Dict[str, Any]]:
        """
        Receives a JSON message from the server.

        Returns:
            The JSON message received

        Raises:
            ConnectionError: When connection is closed
        """
        if self._closed:
            raise ConnectionError("Unable to recieve on closed connection")

        # Decode message
        message_string = self.file.readline()
        if not message_string:
            raise ConnectionError("Connection closed by peer")
        # Parse and strip newline
        return json.loads(message_string.strip())


    def close(self) -> None:
        """Closes the file buffer."""
        if not self._closed: # Updated closed variable
            self._closed = True
            try:
                self.file.close() # close file
            except Exception:
                pass # errors don't matter during close


    def __enter__(self):
        """Context manager support for 'with' pattern"""
        return self


    def __exit__(self, *args):
        """Context manager support for cleanup"""
        # If needed, parse args for exception handling 
        self.close()
        return False