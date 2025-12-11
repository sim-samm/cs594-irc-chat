"""
Demo: Multi-room functionality
Demonstrates: single client joining multiple rooms, sending distinct messages to each room
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.client import Client
from demos.helpers import print_messages

print("=== Multi-Room Demo ===")
print()

# Connect client
print("1. Connecting to server...")
client = Client()
client.send({"type": "hello", "username": "multi_user"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Join first room
print("2. Joining room 'room1'...")
client.send({"type": "join", "room": "room1"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Join second room
print("3. Joining room 'room2'...")
client.send({"type": "join", "room": "room2"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Send message to room1
print("4. Sending message to 'room1'...")
client.send({"type": "send", "room": "room1", "message": "Message for room1"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Send message to room2
print("5. Sending message to 'room2'...")
client.send({"type": "send", "room": "room2", "message": "Message for room2"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
print()

# Cleanup
print("6. Disconnecting...")
client.send({"type": "quit"})
messages = client.collect_messages(timeout=0.5)
print_messages(messages)
client.close()
print()
print("=== Demo Complete ===")
