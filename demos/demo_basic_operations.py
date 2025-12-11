"""
Demo: Basic single-client operations
Demonstrates: connect, create room (via join), list rooms, list users, send message, leave room, disconnect
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.client import Client
from demos.helpers import print_messages

print("=== Basic Operations Demo ===")
print()

# Connect to server
print("1. Connecting to server...")
client = Client()
client.send({"type": "hello", "username": "demo_user"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Join a room (implicitly creates it)
print("2. Joining room 'general'...")
client.send({"type": "join", "room": "general"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# List all rooms
print("3. Listing all rooms...")
client.send({"type": "list_rooms"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# List members of the room
print("4. Listing members of 'general'...")
client.send({"type": "list_users", "room": "general"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Send a message to the room
print("5. Sending message to 'general'...")
client.send({"type": "send", "room": "general", "message": "Hello from demo_user!"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Leave the room
print("6. Leaving room 'general'...")
client.send({"type": "leave", "room": "general"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Disconnect from server
print("7. Disconnecting from server...")
client.send({"type": "quit"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
client.close()
print()
print("=== Demo Complete ===")
