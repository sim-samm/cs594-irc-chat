"""
Demo: Multi-room functionality
Demonstrates: single client joining multiple rooms, sending distinct messages to each room
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.client import Client

print("=== Multi-Room Demo ===")
print()

# Connect client
print("1. Connecting to server...")
client = Client()
client.send({"type": "hello", "username": "multi_user"})
welcome = client.receive()
print(f"   Connected: {welcome['type']}")
print()

# Join first room
print("2. Joining room 'room1'...")
client.send({"type": "join", "room": "room1"})
joined1 = client.receive()
print(f"   Joined: {joined1['type']}")
print()

# Join second room
print("3. Joining room 'room2'...")
client.send({"type": "join", "room": "room2"})
joined2 = client.receive()
print(f"   Joined: {joined2['type']}")
print()

# Send message to room1
print("4. Sending message to 'room1'...")
client.send({"type": "send", "room": "room1", "message": "Message for room1"})
msg1 = client.receive()
print(f"   Received in room1: '{msg1['message']}' from {msg1['from']} in {msg1['room']}")
print()

# Send message to room2
print("5. Sending message to 'room2'...")
client.send({"type": "send", "room": "room2", "message": "Message for room2"})
msg2 = client.receive()
print(f"   Received in room2: '{msg2['message']}' from {msg2['from']} in {msg2['room']}")
print()

# Verify messages are distinct
print("6. Verifying messages are distinct...")
if msg1['room'] == 'room1' and msg2['room'] == 'room2':
    print("   ✓ Messages correctly routed to different rooms")
else:
    print("   ✗ Message routing error")
print()

# Cleanup
print("7. Disconnecting...")
client.send({"type": "quit"})
goodbye = client.receive()
client.close()
print(f"   Disconnected: {goodbye['type']}")
print()
print("=== Demo Complete ===")
