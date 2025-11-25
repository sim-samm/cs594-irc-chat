# CS594 IRC Chat System

Internet Relay Chat (IRC) client-server implementation for CS594 networking class project.

## Overview

This project implements a simplified IRC-style chat system that enables multiple clients to communicate through a central server. The system supports room-based group messaging, private messaging between users, and concurrent multi-client connections.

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
- Private messaging between users
- Graceful client disconnect
- Server disconnect handling
- Graceful crash handling (client and server)

### Technical Requirements
- Thread-safe server implementation with proper synchronization
- Keepalive mechanism (ping/pong) for connection liveness
- Connection timeout detection (15-second timeout)
- Atomic operations for state management
- Broadcast notifications for room membership changes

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
- Implementation (in progress)

## Technical Notes

- **Thread Safety**: All shared state (client registry, room memberships) must be protected with locks
- **Message Framing**: Newline-delimited JSON - each message is a complete JSON object followed by `\n`
- **Validation**: Usernames and room names should be 1-30 characters, alphanumeric with underscores/hyphens. These limits are design choices that balance security, database compatibility, and user experience, and may be adjusted based on application needs.
- **Message Limits**: Messages should be limited to 2000 characters to prevent resource exhaustion. This limit may be adjusted based on expected usage patterns and resource constraints.
- **Keepalive**: Clients should send ping every 6 seconds; 16-second timeout for connection loss detection. These intervals are optimized for testing and development, enabling rapid disconnect detection. Production deployments may use longer intervals to reduce network overhead.

## References

- Python standard library: `socket`, `json`, `threading`
