import json
import socket
from typing import Dict, Any, Optional

class Connection:
    """
    Connection for sending and receiving JSON messages

    Protocol:
    - Message Format: JSON
    - Framing: newline-delimited
    - Encoding: UTF-8
    """

    def __init__(self, sock: socket.socket):
        """
        Args:
            sock: The connected socket
        """
        self.sock = sock  # the connected socket
        self.buffer = b''  # byte buffer for partial reads across receives
        self._closed = False  # flag to manage state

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
        # Serialize JSON and add newline
        message_string = json.dumps(message) + "\n"
        # Encode message as UTF-8
        encoded_message = message_string.encode("utf-8")
        # Send message over socket
        self.sock.sendall(encoded_message)

    def receive(self) -> Dict[str, Any]:
        """
        Receives a JSON message from the server.

        Returns:
            The JSON message received

        Raises:
            ConnectionError: When connection is closed
            socket.timeout: If no data arrives within socket timeout
        """
        if self._closed:
            raise ConnectionError("Unable to receive on closed connection")
        
        while True:
            # Check if we already have a full line in buffer
            if b'\n' in self.buffer:
                line, self.buffer = self.buffer.split(b'\n', 1)
                return json.loads(line.decode("utf-8"))
            
            # Recv more data
            data = self.sock.recv(4096)  # Raises socket.timeout if set
            
            if not data:
                # EOF: if buffer has partial, error; else closed
                if self.buffer:
                    raise ValueError("Incomplete message received")
                raise ConnectionError("Connection closed by peer")
            
            self.buffer += data

    def close(self) -> None:
        """Marks the connection as closed."""
        self._closed = True

    def __enter__(self):
        """Context manager support for 'with' pattern"""
        return self

    def __exit__(self, *args):
        """Context manager support for cleanup"""
        self.close()
        return False