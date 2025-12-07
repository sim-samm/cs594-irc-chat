import socket
import threading
import logging
from typing import Optional, Set, Dict
from protocol.connection import Connection
from protocol.messages import protocol_error, name_taken_error, welcome_message
from protocol.handshake import perform_handshake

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
        authenticated = False
        username: Optional[str] = None
        try:
            with Connection(client_sock) as conn:
                first_message = True # flag for first message
                while self.running:
                    try: 
                        message = conn.receive()
                        if first_message:
                            first_message = False
                            
                            # Perform handshake validation (format checks only)
                            success, username = perform_handshake(conn, message, logger)
                            
                            if success and username:
                                # Atomically check uniqueness and register client
                                with self._registry_lock:
                                    if username in self.clients:
                                        # Username already taken
                                        try:
                                            conn.send(name_taken_error(username))
                                        except Exception:
                                            pass # ignore errors on send
                                        break # username already taken
                                    
                                    # Register client atomically
                                    self.clients[username] = conn
                                    authenticated = True
                                
                                # Send welcome message after successful registration
                                if authenticated:
                                    try:
                                        conn.send(welcome_message(username))
                                        logger.info(f"Client authenticated as {username}")
                                    except Exception as e:
                                        logger.error(f"Failed to send welcome message: {e}")
                                        # Registration succeeded but welcome failed - still authenticated
                                        pass
                            else:
                                break # client not authenticated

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
        