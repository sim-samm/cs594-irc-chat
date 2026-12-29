# CS594 IRC Chat System

A chat server and client that speak a protocol I designed myself.

The fun part of this project was inventing the protocol: deciding how messages are framed, what a handshake looks like, and how rooms, joins, leaves and relays are expressed. I wrote it up as an RFC-style spec, then built the multi-threaded server and the client to match it.

Built for CS 594, a networking course at Portland State, Fall 2025. Solo project, developed through feature branches and pull requests.

## Overview

This project implements a simplified IRC-style chat system that enables multiple clients to communicate through a central server. The system supports room-based group messaging and concurrent multi-client connections.

## Protocol Design

The implementation uses a **JSON-over-TCP** protocol optimized for Python development:

- **Transport**: TCP/IP on port **54321**
- **Message Format**: Newline-delimited JSON (JSONL)
- **Encoding**: UTF-8 throughout
- **Concurrency**: Multi-threaded server supporting simultaneous client connections

This design choice prioritizes:
- Ease of implementation and debugging
- Human-readable message format
- Python-native JSON support
- Rapid prototyping capabilities

## Core Features

### Basic Functionality
- Client connection and authentication with unique usernames
- Room creation and management
- Join/leave rooms
- List available rooms
- List members in a room
- Send messages to rooms
- Join multiple rooms simultaneously
- Send distinct messages to multiple rooms
- Graceful client disconnect
- Server disconnect handling
- Graceful crash handling (client and server)

### Technical Requirements
- Thread-safe server implementation with proper synchronization
- Atomic operations for state management
- Broadcast notifications for room membership changes

## Try it

Needs Python 3.10+ and nothing else (standard library only).

```bash
git clone https://github.com/sim-samm/cs594-irc-chat.git
cd cs594-irc-chat
python3 run_server.py              # terminal 1: server on localhost:54321
python3 client/tui_client.py       # terminal 2: chat client
python3 client/tui_client.py       # terminal 3: a second user
```

In each client pick **1** to connect with a username, **2** to join a room (same name in both), then **5** to chat. Type `/exit` to go back to the menu and **8** to quit.

Prefer to watch? With the server running, try a scripted demo (each takes under a minute):

```bash
python3 demos/demo_multi_user_chat.py
```

## Quick Start

### Protocol Basics

**Connection:**
- Connect to server on TCP port 54321
- Send JSON messages terminated with newline (`\n`)
- First message must be a `hello` message with username

**Example Client Hello:**
```json
{"type": "hello", "username": "alice"}
```

**Example Join Room:**
```json
{"type": "join", "room": "general"}
```

**Example Send Message:**
```json
{"type": "send", "room": "general", "message": "Hello everyone!"}
```

## Project Status

This is an educational project for CS594 (Networking). The documentation phase includes:
- Requirements analysis
- Protocol specification (RFC-style)
- Implementation (complete)

## Technical Notes

- **Thread Safety**: All shared state (client registry, room memberships) must be protected with locks
- **Message Framing**: Newline-delimited JSON - each message is a complete JSON object followed by `\n`
- **Validation**: Usernames and room names should be 1-30 characters, alphanumeric with underscores/hyphens. These limits are design choices that balance security, database compatibility, and user experience, and may be adjusted based on application needs.
- **Message Limits**: Messages should be limited to 2000 characters to prevent resource exhaustion. This limit may be adjusted based on expected usage patterns and resource constraints.

## References

- Python standard library: `socket`, `json`, `threading`
