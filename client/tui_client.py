#!/usr/bin/env python3
"""
Minimal TUI IRC Client
Simple numbered menu interface for IRC chat operations
"""
import sys
import threading
import subprocess
import queue
import time
import socket
from pathlib import Path
from typing import Optional

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.client import Client


class TUIClient:
    """TUI client for IRC chat system"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.username: Optional[str] = None
        self.current_room: Optional[str] = None
        self.connected = False
        self.running = True
    
    def _check_connection(self) -> bool:
        """Check if connection is still alive by checking socket state"""
        if not self.connected or not self.client:
            return False
        
        try:
            # Check if socket is still valid by trying to get peer address
            # This will raise an error if socket is closed
            self.client.sock.getpeername()
            
            # Also check if connection object is marked as closed
            if hasattr(self.client.conn, '_closed') and self.client.conn._closed:
                self._handle_disconnection()
                return False
            
            return True
        except (OSError, ConnectionError, AttributeError):
            # Socket is closed or invalid
            self._handle_disconnection()
            return False
        except Exception:
            # Other errors - assume connection is bad
            self._handle_disconnection()
            return False
    
    def _handle_disconnection(self):
        """Handle disconnection by cleaning up state"""
        self.connected = False
        self.current_room = None
        if self.client:
            try:
                self.client.close()
            except Exception:
                pass
            self.client = None
        print("\n⚠ Connection lost. Please reconnect.")
    
    def _print_menu(self):
        """Display the main menu"""
        # Check connection status before displaying menu
        if self.connected:
            self._check_connection()
        
        print("\n" + "="*50)
        print("IRC Chat Client")
        print("="*50)
        if self.connected:
            print(f"Status: Connected as {self.username}")
            if self.current_room:
                print(f"Current Room: {self.current_room}")
        else:
            print("Status: Not connected")
        print("-"*50)
        print("1. Connect/Authenticate")
        print("2. Join room")
        print("3. List all rooms")
        print("4. List users in current room")
        print("5. Enter chat mode")
        print("6. Leave current room")
        print("7. Run demo scripts")
        print("8. Quit/Disconnect")
        print("="*50)
    
    def _display_response(self, messages):
        """Display server response messages"""
        for msg in messages:
            msg_type = msg.get("type", "unknown")
            if msg_type == "welcome":
                print(f"✓ Connected: {msg.get('message', '')}")
            elif msg_type == "joined":
                self.current_room = msg.get("room")
                users = msg.get("users", [])
                print(f"✓ Joined room '{self.current_room}'")
                print(f"  Users in room: {', '.join(users)}")
            elif msg_type == "room_list":
                rooms = msg.get("rooms", [])
                if rooms:
                    print(f"✓ Available rooms: {', '.join(rooms)}")
                else:
                    print("✓ No rooms available")
            elif msg_type == "user_list":
                users = msg.get("users", [])
                room = msg.get("room", "")
                if users:
                    print(f"✓ Users in '{room}': {', '.join(users)}")
                else:
                    print(f"✓ No users in '{room}'")
            elif msg_type == "left":
                room = msg.get("room", "")
                print(f"✓ Left room '{room}'")
                if self.current_room == room:
                    self.current_room = None
            elif msg_type == "message":
                from_user = msg.get("from", "")
                message = msg.get("message", "")
                print(f"[{from_user}]: {message}")
            elif msg_type == "user_joined":
                username = msg.get("username", "")
                print(f"→ {username} joined the room")
            elif msg_type == "user_left":
                username = msg.get("username", "")
                print(f"← {username} left the room")
            elif msg_type == "error":
                code = msg.get("code", "ERROR")
                message = msg.get("message", "")
                print(f"✗ Error ({code}): {message}")
            elif msg_type == "goodbye":
                print("✓ Disconnected from server")
            else:
                print(f"Response: {msg}")
    
    def _connect(self):
        """Menu option 1: Connect and authenticate"""
        # Check if already connected and connection is still alive
        if self.connected:
            if self._check_connection():
                print("Already connected!")
                return
            # Connection is dead, allow reconnection
            self._handle_disconnection()
        
        username = input("Enter username: ").strip()
        if not username:
            print("Username cannot be empty")
            return
        
        try:
            self.client = Client()
            self.client.send({"type": "hello", "username": username})
            messages = self.client.collect_messages()
            
            # Check for errors
            error = next((m for m in messages if m.get("type") == "error"), None)
            if error:
                self._display_response(messages)
                self.client.close()
                self.client = None
                return
            
            self.username = username
            self.connected = True
            self._display_response(messages)
        except (ConnectionError, OSError, socket.error) as e:
            print(f"✗ Connection error: {e}")
            self._handle_disconnection()
        except Exception as e:
            print(f"✗ Error: {e}")
            if self.client:
                self.client.close()
                self.client = None
    
    def _join_room(self):
        """Menu option 2: Join a room"""
        if not self.connected or not self._check_connection():
            print("Not connected! Connect first (option 1)")
            return
        
        room = input("Enter room name: ").strip()
        if not room:
            print("Room name cannot be empty")
            return
        
        try:
            self.client.send({"type": "join", "room": room})
            messages = self.client.collect_messages()
            self._display_response(messages)
        except (ConnectionError, OSError, socket.error) as e:
            print(f"✗ Connection error: {e}")
            self._handle_disconnection()
        except Exception as e:
            print(f"✗ Error: {e}")
    
    def _list_rooms(self):
        """Menu option 3: List all rooms"""
        if not self.connected or not self._check_connection():
            print("Not connected! Connect first (option 1)")
            return
        
        try:
            self.client.send({"type": "list_rooms"})
            messages = self.client.collect_messages()
            self._display_response(messages)
        except (ConnectionError, OSError, socket.error) as e:
            print(f"✗ Connection error: {e}")
            self._handle_disconnection()
        except Exception as e:
            print(f"✗ Error: {e}")
    
    def _list_users(self):
        """Menu option 4: List users in current room"""
        if not self.connected or not self._check_connection():
            print("Not connected! Connect first (option 1)")
            return
        
        if not self.current_room:
            print("Not in any room! Join a room first (option 2)")
            return
        
        try:
            self.client.send({"type": "list_users", "room": self.current_room})
            messages = self.client.collect_messages()
            self._display_response(messages)
        except (ConnectionError, OSError, socket.error) as e:
            print(f"✗ Connection error: {e}")
            self._handle_disconnection()
        except Exception as e:
            print(f"✗ Error: {e}")
    
    def _chat_mode(self):
        """Menu option 5: Enter interactive chat mode"""
        if not self.connected or not self._check_connection():
            print("Not connected! Connect first (option 1)")
            return
        
        if not self.current_room:
            print("Not in any room! Join a room first (option 2)")
            return
        
        print(f"\n--- Chat Mode: {self.current_room} ---")
        print("Type messages to send. Type '/exit' or '/leave' to return to menu.")
        print("-"*50)
        
        # Message queue for thread-safe communication
        message_queue = queue.Queue()
        # Event to signal polling thread to stop
        stop_polling = threading.Event()
        # Clear any old messages from the queue (from previous chat sessions or other rooms)
        # by draining the queue
        try:
            while True:
                message_queue.get_nowait()
        except queue.Empty:
            pass
        
        def poll_messages():
            """Background thread to poll for incoming messages"""
            while not stop_polling.is_set() and self.running and self.connected:
                try:
                    if self.client:
                        messages = self.client.collect_messages(idle_time=0.5)
                        for msg in messages:
                            message_queue.put(msg)
                except (ConnectionError, OSError, socket.error):
                    # Connection lost, signal disconnection
                    message_queue.put({"type": "connection_lost"})
                    break
                except Exception:
                    break
        
        # Start background polling thread
        poll_thread = threading.Thread(target=poll_messages, daemon=True)
        poll_thread.start()
        
        def display_messages():
            """Background thread to continuously display incoming messages"""
            while not stop_polling.is_set() and self.running and self.connected:
                try:
                    # Wait for message with timeout to allow checking stop_polling
                    try:
                        msg = message_queue.get(timeout=0.1)
                    except queue.Empty:
                        continue
                    
                    msg_type = msg.get("type", "")
                    # Get current room (may have changed if user switched, but they'd need to exit chat first)
                    current_room = self.current_room
                    if not current_room:
                        break  # No longer in a room
                    
                    if msg_type == "message":
                        # Only display messages for the current chat room
                        msg_room = msg.get("room", "")
                        if msg_room != current_room:
                            continue  # Skip messages from other rooms
                        from_user = msg.get("from", "")
                        message = msg.get("message", "")
                        # Skip echo of our own messages (already displayed)
                        if from_user != self.username:
                            print(f"\n[{from_user}]: {message}")
                            print(f"[{current_room}] > ", end='', flush=True)
                    elif msg_type == "user_joined":
                        # Only display join events for the current chat room
                        msg_room = msg.get("room", "")
                        if msg_room != current_room:
                            continue
                        username = msg.get("username", "")
                        print(f"\n→ {username} joined")
                        print(f"[{current_room}] > ", end='', flush=True)
                    elif msg_type == "user_left":
                        # Only display leave events for the current chat room
                        msg_room = msg.get("room", "")
                        if msg_room != current_room:
                            continue
                        username = msg.get("username", "")
                        print(f"\n← {username} left")
                        print(f"[{current_room}] > ", end='', flush=True)
                    elif msg_type == "error":
                        code = msg.get("code", "")
                        message = msg.get("message", "")
                        print(f"\n✗ Error ({code}): {message}")
                        print(f"[{current_room}] > ", end='', flush=True)
                    elif msg_type == "connection_lost":
                        print("\n⚠ Connection lost during chat.")
                        self._handle_disconnection()
                        break
                except Exception:
                    break
        
        # Start message display thread
        display_thread = threading.Thread(target=display_messages, daemon=True)
        display_thread.start()
        
        # Main input loop
        try:
            while self.running and self.connected and self.current_room:
                try:
                    user_input = input(f"[{self.current_room}] > ").strip()
                    
                    if not user_input:
                        continue
                    
                    if user_input in ("/exit", "/leave"):
                        break
                    
                    # Display message immediately
                    print(f"[You]: {user_input}")
                    
                    # Send message
                    try:
                        self.client.send({
                            "type": "send",
                            "room": self.current_room,
                            "message": user_input
                        })
                    except (ConnectionError, OSError, socket.error) as e:
                        print(f"✗ Connection error: {e}")
                        self._handle_disconnection()
                        break
                    except Exception as e:
                        print(f"✗ Error sending message: {e}")
                        break
                        
                except (EOFError, KeyboardInterrupt):
                    break
                        
                except (EOFError, KeyboardInterrupt):
                    break
        except Exception as e:
            print(f"✗ Error in chat mode: {e}")
        finally:
            # Signal polling thread to stop
            stop_polling.set()
            # Give thread a moment to finish
            time.sleep(0.1)
        
        print("\n--- Exited chat mode ---")
    
    def _leave_room(self):
        """Menu option 6: Leave current room"""
        if not self.connected or not self._check_connection():
            print("Not connected! Connect first (option 1)")
            return
        
        if not self.current_room:
            print("Not in any room!")
            return
        
        try:
            self.client.send({"type": "leave", "room": self.current_room})
            messages = self.client.collect_messages()
            self._display_response(messages)
        except (ConnectionError, OSError, socket.error) as e:
            print(f"✗ Connection error: {e}")
            self._handle_disconnection()
        except Exception as e:
            print(f"✗ Error: {e}")
    
    def _run_demos(self):
        """Menu option 7: Run demo scripts"""
        demo_dir = Path(__file__).parent.parent / "demos"
        demos = [
            "demo_basic_operations.py",
            "demo_multi_user_chat.py",
            "demo_multi_room.py"
        ]
        
        print("\nAvailable demos:")
        for i, demo in enumerate(demos, 1):
            print(f"  {i}. {demo}")
        print("  0. Cancel")
        
        try:
            choice = input("\nSelect demo (0-3): ").strip()
            if choice == "0":
                return
            
            demo_num = int(choice)
            if 1 <= demo_num <= len(demos):
                demo_file = demo_dir / demos[demo_num - 1]
                print(f"\n--- Running {demos[demo_num - 1]} ---\n")
                subprocess.run([sys.executable, str(demo_file)])
                print(f"\n--- Demo complete ---")
            else:
                print("Invalid choice")
        except (ValueError, KeyboardInterrupt):
            print("Cancelled")
        except Exception as e:
            print(f"✗ Error running demo: {e}")
    
    def _quit(self):
        """Menu option 8: Quit and disconnect"""
        if self.connected and self.client:
            try:
                self.client.send({"type": "quit"})
                messages = self.client.collect_messages()
                self._display_response(messages)
            except Exception:
                pass
            finally:
                if self.client:
                    self.client.close()
        
        self.connected = False
        self.username = None
        self.current_room = None
        self.client = None
        self.running = False
        print("Goodbye!")
    
    def run(self):
        """Main loop"""
        print("Welcome to IRC Chat Client!")
        
        while self.running:
            try:
                self._print_menu()
                choice = input("\nSelect option (1-8): ").strip()
                
                if choice == "1":
                    self._connect()
                elif choice == "2":
                    self._join_room()
                elif choice == "3":
                    self._list_rooms()
                elif choice == "4":
                    self._list_users()
                elif choice == "5":
                    self._chat_mode()
                elif choice == "6":
                    self._leave_room()
                elif choice == "7":
                    self._run_demos()
                elif choice == "8":
                    self._quit()
                    break
                else:
                    print("Invalid choice. Please select 1-8.")
            except (EOFError, KeyboardInterrupt):
                print("\n\nInterrupted. Quitting...")
                self._quit()
                break
            except Exception as e:
                print(f"✗ Unexpected error: {e}")


def main():
    """Entry point"""
    client = TUIClient()
    client.run()


if __name__ == "__main__":
    main()
