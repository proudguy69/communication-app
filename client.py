import RNS
import os
import time

RNS.Reticulum()  # Connects to local rnsd instance

IDENTITY_FILE = "receiver_identity"
USERNAME = input("Username: ")

# Load or create identity
if os.path.isfile(IDENTITY_FILE):
    identity = RNS.Identity.from_file(IDENTITY_FILE)
else:
    identity = RNS.Identity()
    identity.to_file(IDENTITY_FILE)

# Print public key for sender
print("Public key (share this):")
print(identity.get_public_key().hex())

# Create inbound destination
in_destination = RNS.Destination(
    identity,
    RNS.Destination.IN,
    RNS.Destination.SINGLE,
    "example",
    "chat"
)

def packet_callback(message, packet):
    print(f"\nReceived: {message.decode()}\n> ", end="", flush=True)

in_destination.set_packet_callback(packet_callback)
in_destination.announce() # added this line

key = input("Public Key (hex): ")
peer_identity = RNS.Identity()
peer_identity.load_public_key(bytes.fromhex(key))
out_destination = RNS.Destination(
    peer_identity,
    RNS.Destination.OUT,
    RNS.Destination.SINGLE,
    "example",
    "chat"
)

RNS.Transport.request_path(out_destination.hash)
print("Waiting for path...")
while not RNS.Transport.has_path(out_destination.hash):
    time.sleep(0.25)

print("Path established. You can send messages.")
print("> ", end="", flush=True)

while True:
    msg = input()
    if msg.strip() == "":
        continue

    msg = f"[{USERNAME}] {msg}"

    packet = RNS.Packet(out_destination, msg.encode())
    packet.send()
    print("> ", end="", flush=True)