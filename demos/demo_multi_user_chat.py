"""
Demo: Multi-user chat in shared room
Demonstrates: multiple clients connecting, joining same room, exchanging messages
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from client.client import Client
from demos.helpers import print_messages

print("=== Multi-User Chat Demo ===")
print()

# Create three clients
print("1. Connecting three clients...")
alice = Client()
bob = Client()
charlie = Client()

# All connect and authenticate
alice.send({"type": "hello", "username": "alice"})
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")

bob.send({"type": "hello", "username": "bob"})
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")

charlie.send({"type": "hello", "username": "charlie"})
messages = charlie.collect_messages(timeout=0.5)
print_messages(messages, prefix="Charlie")
print()

# All join the same room
print("2. All clients joining room 'chat'...")
alice.send({"type": "join", "room": "chat"})
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")

bob.send({"type": "join", "room": "chat"})
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")
# Alice receives user_joined broadcast
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")

charlie.send({"type": "join", "room": "chat"})
messages = charlie.collect_messages(timeout=0.5)
print_messages(messages, prefix="Charlie")
# Alice and Bob receive user_joined broadcasts
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")
print()

# Conversation
print("3. Starting conversation...")
alice.send({"type": "send", "room": "chat", "message": "Hello everyone!"})
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")
messages = charlie.collect_messages(timeout=0.5)
print_messages(messages, prefix="Charlie")
print()

bob.send({"type": "send", "room": "chat", "message": "Hi Alice!"})
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")
messages = charlie.collect_messages(timeout=0.5)
print_messages(messages, prefix="Charlie")
print()

charlie.send({"type": "send", "room": "chat", "message": "Hey both!"})
messages = charlie.collect_messages(timeout=0.5)
print_messages(messages, prefix="Charlie")
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")
print()

# Cleanup
print("4. Disconnecting all clients...")
alice.send({"type": "quit"})
messages = alice.collect_messages(timeout=0.5)
print_messages(messages, prefix="Alice")
alice.close()

bob.send({"type": "quit"})
messages = bob.collect_messages(timeout=0.5)
print_messages(messages, prefix="Bob")
bob.close()

charlie.send({"type": "quit"})
messages = charlie.collect_messages(timeout=0.5)
print_messages(messages, prefix="Charlie")
charlie.close()

print("   All clients disconnected")
print()
print("=== Demo Complete ===")
