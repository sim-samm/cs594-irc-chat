"""
Demo: Multi-user chat in shared room
Demonstrates: multiple clients connecting, joining same room, exchanging messages
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.client import Client

print("=== Multi-User Chat Demo ===")
print()

# Create three clients
print("1. Connecting three clients...")
alice = Client()
bob = Client()
charlie = Client()

# All connect and authenticate
alice.send({"type": "hello", "username": "alice"})
alice_welcome = alice.receive()
print(f"   Alice connected: {alice_welcome['type']}")

bob.send({"type": "hello", "username": "bob"})
bob_welcome = bob.receive()
print(f"   Bob connected: {bob_welcome['type']}")

charlie.send({"type": "hello", "username": "charlie"})
charlie_welcome = charlie.receive()
print(f"   Charlie connected: {charlie_welcome['type']}")
print()

# All join the same room
print("2. All clients joining room 'chat'...")
alice.send({"type": "join", "room": "chat"})
alice_joined = alice.receive()
print(f"   Alice joined: {alice_joined['type']}")

bob.send({"type": "join", "room": "chat"})
bob_joined = bob.receive()
print(f"   Bob joined: {bob_joined['type']}")
alice_user_joined = alice.receive()  # Alice receives notification
print(f"   Alice received: {alice_user_joined['type']}")

charlie.send({"type": "join", "room": "chat"})
charlie_joined = charlie.receive()
print(f"   Charlie joined: {charlie_joined['type']}")
alice_user_joined2 = alice.receive()  # Alice receives notification
bob_user_joined = bob.receive()  # Bob receives notification
print(f"   Alice and Bob received: user_joined notifications")
print()

# Conversation
print("3. Starting conversation...")
alice.send({"type": "send", "room": "chat", "message": "Hello everyone!"})
alice_msg = alice.receive()
bob_msg = bob.receive()
charlie_msg = charlie.receive()
print(f"   Alice sent: '{alice_msg['message']}'")
print(f"   Bob received: '{bob_msg['message']}' from {bob_msg['from']}")
print(f"   Charlie received: '{charlie_msg['message']}' from {charlie_msg['from']}")
print()

bob.send({"type": "send", "room": "chat", "message": "Hi Alice!"})
bob_msg2 = bob.receive()
alice_msg2 = alice.receive()
charlie_msg2 = charlie.receive()
print(f"   Bob sent: '{bob_msg2['message']}'")
print(f"   Alice received: '{alice_msg2['message']}' from {alice_msg2['from']}")
print(f"   Charlie received: '{charlie_msg2['message']}' from {charlie_msg2['from']}")
print()

charlie.send({"type": "send", "room": "chat", "message": "Hey both!"})
charlie_msg3 = charlie.receive()
alice_msg3 = alice.receive()
bob_msg3 = bob.receive()
print(f"   Charlie sent: '{charlie_msg3['message']}'")
print(f"   Alice received: '{alice_msg3['message']}' from {alice_msg3['from']}")
print(f"   Bob received: '{bob_msg3['message']}' from {bob_msg3['from']}")
print()

# Cleanup
print("4. Disconnecting all clients...")
alice.send({"type": "quit"})
alice.receive()
alice.close()

bob.send({"type": "quit"})
bob.receive()
bob.close()

charlie.send({"type": "quit"})
charlie.receive()
charlie.close()

print("   All clients disconnected")
print()
print("=== Demo Complete ===")
