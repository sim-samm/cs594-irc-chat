import socket
import threading
import logging
import re
from typing import Optional, Set, Dict
from protocol.connection import Connection
from protocol.messages import welcome_message, error_message, protocol_error, name_taken_error, invalid_name_error

logger = logging.getLogger(__name__)

class Server:
    """
    IRC server handling multiple client connections

    Specifications
    - Port: 54321 for TCP listening
    - Connections: handled concurrently with threading
    - Message Format: JSON
    """

    def __init__(self, host: str = 'localhost', port: int = 54321):
        """
        Args:
            hosts: The host address to bind to
            port: The listening port
        """
        self.host = host # host to bind to
        self.port = port # port to listen on
        self.server_sock: Optional[socket.socket] = None # the socket, type hint
        self.running = False # flag for running server
        self.client_threads: Set[threading.Thread] = set() # set of client threads, type hint
        self._lock = threading.Lock() # lock for thread management
        self.clients: Dict[str, Connection] = {} # client registry, keyed by username
        self._registry_lock = threading.Lock() # lock for client registry

    def start(self) -> None:
        """ Starts the server. Runs until stop() is called."""
        # Create socket using IPv4 and TCP
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Allow socket to be reused
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Set timeout so accept() doesn't block forever
        self.server_sock.settimeout(1.0)

        # Bind to host and listen
        self.server_sock.bind((self.host, self.port))
        self.server_sock.listen()
        self.running = True # update running flag

        logger.info(f"Server listening on {self.host}:{self.port}")

        # Accept client connections
        while self.running:
            try:
                client_sock, client_addr = self.server_sock.accept()
                logger.info(f"Client connected from {client_addr}")

                # Create thread for client
                thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_sock, client_addr),
                    daemon=False # for proper jions
                )
                thread.start()

                # Add active thread to client list
                with self._lock:
                    self.client_threads.add(thread)
                    # Clean up inactive threads
                    self.client_threads = {t for t in self.client_threads if t.is_alive()}
            
            # Handle timeout from client connection to socket
            except socket.timeout:
                continue # check if server is still running
            
            # Handle socket closed during shutdown
            except OSError:
                if self.running:
                    raise
    

    def _handle_client(self, client_sock: socket.socket, client_addr: tuple) -> None:
        "Handle messages from a client within its thread"
        try:
            with Connection(client_sock) as conn:
                first_message = True # flag for first message
                while self.running:
                    try: 
                        message = conn.receive()
                        if first_message:
                            first_message = False
                            authenticated = self._handshake(conn, message, client_addr)
                            if not authenticated:
                                break # client not authenticated
                        
                            username = message["username"] # store for cleanup

                        else:
                            # Check if client is authenticated
                            if not authenticated:
                                try:
                                    conn.send(protocol_error("not authenticated"))
                                except Exception:
                                    pass # ignore errors on send
                                break # client not authenticated
                            
                            # TODO: Process message
                            

                    except ConnectionError:
                        logger.info(f"Client {client_addr} disconnected")
                        break # client disconnected

        except Exception as e:
            logger.error(f"Error handling client {client_addr}: {e}")

        finally:
            # Remove client from registry
            if authenticated and username:
                with self._registry_lock:
                    self.clients.pop(username, None)
            try:
                client_sock.close()
            except Exception:
                pass # ignore errors on close
            logger.info(f"Closed connection to {client_addr}")


    def stop(self) -> None:
        """Stops the server"""
        self.running = False # update running flag

        # Close socket
        if self.server_sock:
            try:
                self.server_sock.close()
            except Exception:
                pass # ignore errors on close
        
        # Wait for threads to finish
        with self._lock:
            threads = list(self.client_threads)

        for thread in threads:
            thread.join(timeout=2.0)
            if thread.is_alive():
                logger.warning(f"Thread {thread.name} did not finish in time")
        
        logger.info("Server stopped")
        

    def _validate_username(self, username: str) -> bool:
        """
        Validate a username.

        Args:
            username: The username to validate

        Returns:
            True if the username is valid, False otherwise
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
        # Check if username is already taken
        with self._registry_lock:
            if username in self.clients:
                return False
        # Username is valid
        return True


    def _authenticate_client(self, conn: Connection, message: dict, client_addr: tuple) -> bool:
        """
        Authenticate a client to the server.

        Args:
            conn: The connection to the client
            message: The hello message from the client
            client_addr: The address of the client

        Returns:
            True if the authentication is successful, False otherwise
        """

        # Check for username
        if "username" not in message:
            try: 
                conn.send(protocol_error("missing 'username' field in hello message"))
            except Exception:
                pass # ignore errors on send
            return False
        
        username = message["username"]
        # Validate username
        if not self._validate_username(username):
            try:
                conn.send(invalid_name_error(username))
            except Exception:
                pass # ignore errors on send
            return False

        # Check if username is unique
        with self._registry_lock:
            if username in self.clients:
                try:
                    conn.send(name_taken_error(username))
                except Exception:
                    pass # ignore errors on send
                return False
        # Register client
            self.clients[username] = conn

        # Send welcome message
        try:
            conn.send(welcome_message(username))
            logger.info(f"Client {client_addr} authenticated as {username}")
            return True
        except Exception as e:
            # Log error and remove client from registry
            with self._registry_lock:
                    self.clients.pop(username, None)
            logger.error(f"Failed to send welcome to {client_addr}: {e}")
            return False
    

    def _handshake(self, conn: Connection, message: dict, client_addr: tuple) -> bool:
        """
        Perform the handshake with a client.

        Args:
            conn: The connection to the client
            message: The hello message from the client
            client_addr: The address of the client
        """
        # Check if message is a hello message
        if message["type"] != "hello":
            try:
                conn.send(protocol_error("expected 'hello' message"))
            except Exception:
                pass # ignore errors on send
                logger.warning(f"Client {client_addr} sent invalid hello message: {message}")
            return False
        
        # Authenticate client
        return self._authenticate_client(conn, message, client_addr)
        