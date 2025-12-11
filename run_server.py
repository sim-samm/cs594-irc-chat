from server.server import Server
import signal
import sys
import logging

logging.basicConfig(level=logging.INFO)
server = Server()

def signal_handler(sig, frame):
    server.stop()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

print("Starting IRC server on localhost:54321...")
print("Press Ctrl+C to stop")
server.start()
