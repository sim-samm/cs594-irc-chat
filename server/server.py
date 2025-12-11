import socket
import threading
import logging
import time
from typing import Optional, Set, Dict
from protocol.connection import Connection
from protocol.validation import (
    validate_hello_message, 
    validate_room_name,
    validate_message_content,
    validate_message_format,
    validate_leave_message,
    validate_list_users_message
)
from protocol.messages import (
    protocol_error, 
    name_taken_error, 
    welcome_message,
    invalid_name_error,
    joined_message,
    user_joined_message,
    list_rooms_message,
    user_left_message,
    user_list_message,
    invalid_message_error,
    not_in_room_error,
    room_message,
    left_message,
    goodbye_message
)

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
        self.rooms: Dict[str, Set[str]] = {} # room registry, keyed by room name
        self._room_lock = threading.Lock() # lock for room registry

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
                    daemon=True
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
        client_sock.settimeout(120.0)
        try:
            with Connection(client_sock) as conn:
                first_message = True # flag for first message
                while self.running:
                    try: 
                        message = conn.receive()
                        if first_message:
                            first_message = False
                            
                            # Validate hello message
                            success, username = validate_hello_message(conn, message, logger)
                            
                            # Register client
                            if success and username:
                                with self._registry_lock:
                                    if username in self.clients: # Username already taken
                                        try:
                                            conn.send(name_taken_error(username))
                                        except Exception:
                                            pass # ignore errors on send
                                        break 
                                    
                                    self.clients[username] = conn
                                    authenticated = True
                                
                                # Send welcome message
                                if authenticated:
                                    try:
                                        conn.send(welcome_message(username))
                                        logger.info(f"Client authenticated as {username}")
                                    except Exception as e:
                                        logger.error(f"Failed to send welcome message: {e}")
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
                            
                            # Process message
                            self._process_message(conn, message, username)
                            
                    except ConnectionError as e: # client disconnected
                        if "graceful disconnect" in str(e):
                            logger.info(f"Client {username} requested graceful disconnect")
                        else:
                            logger.info(f"Client {username} disconnected")
                        break
                    except socket.timeout:
                        logger.warning(f"Client {username} timed out")
                        break
        except Exception as e:
            logger.error(f"Error handling client {client_addr}: {e}")

        finally:
            # Remove client from registry and rooms
            if authenticated and username:
                self._remove_client_from_all_rooms(username)
            try:
                client_sock.close()
            except Exception:
                pass # ignore errors on close
            logger.info(f"Closed connection to {client_addr}")


    def _process_message(self, conn: Connection, message: dict, username: str) -> None:
        """
        Process a message from a client
        
        Args:
            conn: The client connection
            message: The message
            username: The client username
        """
        msg_type = message.get("type")

        if msg_type == "join":
            self._handle_join_room(conn, message, username)
        elif msg_type == "list_rooms":
            self._handle_list_rooms(conn)
        elif msg_type == "list_users":
            self._handle_list_users(conn, message)
        elif msg_type == "send":
            self._relay_message(conn, message, username)
        elif msg_type == "leave":
            self._handle_leave_room(conn, message, username)
        elif msg_type == "quit":
            self._handle_quit(conn, username)
        else:
            try:
                conn.send(protocol_error(f"unknown message type: {msg_type}"))
            except Exception:
                pass # ignore errors on send
            logger.warning(f"Unknown message type: {msg_type}")
    
    def _handle_join_room(self, conn: Connection, message: dict, username: str) -> None:
        """
        Handle a join room message from a client
        
        Args:
            conn: The client connection
            message: The join room message
            username: The client username
        """
        if "room" not in message:
            try:
                conn.send(protocol_error("missing 'room' field in join message"))
            except Exception:
                pass # ignore errors on send
            return
        
        room = message["room"]
        if not validate_room_name(room):
            try:
                conn.send(invalid_name_error(room, "room"))
            except Exception:
                pass # ignore errors on send
            return
        
        # Check / create room and add client to room
        with self._room_lock:
            if room not in self.rooms:
                self.rooms[room] = set()
            self.rooms[room].add(username)
            users = sorted(list(self.rooms[room])) # for broadcasting
        
        users_copy = users.copy() # for message payload

        # Send joined message
        try:
            conn.send(joined_message(room, users_copy))
        except Exception as e:
            logger.error(f"Failed to send joined message: {e}")
        
        self._broadcast_to_room(room, user_joined_message(room, username, users_copy))


    def _broadcast_to_room(self, room: str, message: dict, exclude: Optional[str] = None) -> None:
        """
        Broadcast a message to all clients in a room
        
        Args:
            room: The room name
            message: The message to broadcast
        """
        with self._room_lock:
            if room not in self.rooms:
                return
            members = list(self.rooms[room])
        
        to_send = []
        with self._registry_lock:
            for member in members:
                if exclude and member == exclude:
                    continue # skip excluded member
                if member in self.clients:
                    to_send.append((member, self.clients[member]))
        
        for member, conn in to_send:
            try:
                conn.send(message)
                logger.debug(f"Broadcast message to {member} in room {room}")
            except BrokenPipeError:
                logger.debug(f"Ignoring broken pipe to {member} during shutdown")
                continue
            except Exception as e:
                logger.error(f"Failed to broadcast message to {member}: {e}")
    

    def _handle_list_rooms(self, conn: Connection) -> None:
        """
        Handle a list rooms message from a client
        
        Args:
            conn: The client connection
        """
        # List of all rooms
        with self._room_lock:
            rooms = sorted(list(self.rooms.keys()))

        # Send list rooms message
        try:
            conn.send(list_rooms_message(rooms))
        except Exception as e:
            logger.error(f"Failed to send list_rooms response: {e}")
    

    def _handle_list_users(self, conn: Connection, message: dict) -> None:
        """
        Handle a list users message from a client
        
        Args:
            conn: The client connection
            message: The list users message
        """
        if not validate_list_users_message(message, conn):
            return
        
        # Get list of users in room
        room = message["room"]
        with self._room_lock:
            users = sorted(list(self.rooms.get(room, set())))

        # Send user list message
        try:
            conn.send(user_list_message(room, users))
        except Exception as e:
            logger.error(f"Failed to send user list message: {e}")

    
    def _relay_message(self, conn: Connection, message: dict, username: str) -> None:
        """
        Relay a message from a client in a room to all clients in the room (including the sender)
        
        Args:
            conn: The client connection
            message: The message
            username: The client username
        """

        # Validate message format
        if not validate_message_format(message, conn):
            return
        
        room = message["room"]
        message_content = message["message"]

        if not validate_message_content(message_content, conn):
            return
        
        # Check if client is in room
        with self._room_lock:
            if room not in self.rooms or username not in self.rooms[room]:
                try:
                    conn.send(not_in_room_error(room))
                except Exception:
                    pass # ignore errors on send
                return
        
        # Relay message to all clients in room (including the sender)
        timestamp = int(time.time())
        relay_msg = room_message(room, username, message_content, timestamp)
        logger.debug(f"Relaying message from {username} to room {room}: {relay_msg}")
        self._broadcast_to_room(room, relay_msg)


    def _handle_leave_room(self, conn: Connection, message: dict, username: str) -> None:
        """
        Handle a leave room message from a client
        
        Args:
            conn: The client connection
            message: The leave room message
            username: The client username
        """

        if not validate_leave_message(message, conn):
            return
        
        room = message["room"]
        
        # Check if client is in room
        with self._room_lock:
            if room not in self.rooms or username not in self.rooms[room]:
                try:
                    conn.send(not_in_room_error(room))
                except Exception:
                    pass # ignore errors on send
                return
        
            # Remove client from room
            self.rooms[room].remove(username)
            remaining_users = sorted(list(self.rooms[room])) # for message payload

            # Clean up empty rooms
            room_is_empty = len(remaining_users) == 0
            if room_is_empty:
                self.rooms.pop(room)

        # Send left message
        try:
            conn.send(left_message(room))
        except Exception as e:
            logger.error(f"Failed to send left message: {e}")

        # Broadcast user left message to remaining users in room
        if not room_is_empty:
            self._broadcast_to_room(room, user_left_message(room, username, remaining_users), exclude=username)


    def _remove_client_from_all_rooms(self, username: str) -> None:
        """
        Remove a client from all rooms they are in
        
        Args:
            username: The client username
        """
        # Remove client from rooms and clean up empty rooms
        rooms_affected = []
        rooms_to_remove = []
        with self._room_lock:
            for room, members in self.rooms.items():
                if username in members:
                    members.remove(username)
                    rooms_affected.append((room, sorted(list(members))))
                if len(members) == 0: 
                    rooms_to_remove.append(room)
            for room in rooms_to_remove:
                self.rooms.pop(room, None)
        
        # Broadcast user left message to remaining users in rooms
        for room, remaining_members in rooms_affected:
            self._broadcast_to_room(room, user_left_message(room, username, remaining_members))
        
        # Remove client from registry
        with self._registry_lock:
            self.clients.pop(username, None)


    def _handle_quit(self, conn: Connection, username: str) -> None:
        """
        Handle a quit message from a client
        
        Args:
            conn: The client connection
            username: The client username
        """
        # Send goodbye message
        try:
            conn.send(goodbye_message())
        except Exception as e:
            logger.error(f"Failed to send goodbye message: {e}")
        
        # Raise connection error to break out of client thread to close connection
        raise ConnectionError("graceful disconnect")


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
            thread.join(timeout=1.0)
            if thread.is_alive():
                logger.warning(f"Thread {thread.name} did not finish in time")
        
        logger.info("Server stopped")
        