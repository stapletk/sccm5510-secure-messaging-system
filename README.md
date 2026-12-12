# Secure Messaging System: README

<!--
HOW TO COMPLETE THIS FILE
- Replace every ___ with your own answer. 
- Keep answers short: one or two sentences is usually enough.
- "Where" means the file, the function, and the line numbers, e.g. messaging_client.py, protect_message, lines 120-138
  Check the line numbers are correct in the version you submit.
- If you have not fully met a requirement, say so and explain what is missing.
-->

---

## 1. Keys

List every key or key pair your system uses, one per row. The first row is a
worked example showing the level of detail expected; replace it with your own.

| Key | Algorithm | Long-term or short-term? | Held by | Used for | Created in (file, function, lines) |
|---|---|---|---|---|---|
| User key agreement key pair | X25519 Diffie-Hellman | Long-term | Each user (private); others hold the public half | Diffie-Hellman key agreement to derive shared conversation keys | messaging_client.py, create_identity, lines 288-296 |
| User signing key pair | Ed25519 | Long-term | Each user (private); other users hold the public half | Signing requests and authenticating public keys | messaging_client.py, create_identity, lines 291-312 |
| Conversation shared key | X25519 Diffie-Hellman + HKDF-SHA256 derived 256-bit symmetric key | Long-term per peer relationship (persistent) | Both communicating peers | Encrypting and authenticating messages with AES-GCM | messaging_client.py, agree_key, lines 561-582 |
| Server TLS key pair | RSA-2048 | Long-term | Server | TLS server authentication and HTTPS channel protection | messaging_server.py, setup_server_security, lines 205-265 |

---

## 2. Security requirements

For each requirement, explain in one or two sentences how your design meets it, then point to the code that does it. 
If you did not fully meet it, say what is missing instead.

### SR1: Secure channel to the server
> Traffic between a client and the server is confidential and cannot be modified undetected, and a client can tell it is talking to the genuine server rather than an impostor.

| | |
|---|---|
| How your design meets this | Server uses HTTPS with TLS and a persistent self-signed certificate. Clients verify the server certificate using server_cert.pem, providing Confidentiality and Integrity and server authentication for all client-server traffic |
| Where (file, function, lines) | messaging_server.py, setup_server_security, lines 205-265; messaging_client.py, URL_SCHEME, lines 137; messaging_client.py, server_options, lines 393-412 |

### SR2: The server can authenticate a client
> A user cannot make requests as another user.

| | |
|---|---|
| How your design meets this | Each request contains a clientID, timestamp, and an Ed25519 signature covering the HTTP method, path, body, and timestamp. The server verifies the signature using the public key and rejects requests that are older than 10 seconds. Server also checks if the request caller matches the envelope's sender field. |
| Where (file, function, lines) | messaging_client.py, auth_headers, lines 435-450; messaging_server.py, get_caller, lines 295-335; messaging_server.py, check_envelope, lines 515-518 |

### SR3: Two clients establish a shared secret key
> Two clients can establish a shared secret key that the server, and anyone else, cannot learn.

| | |
|---|---|
| How your design meets this | Clients use x25519 Diffie-Hellman Key agreement. Each clients combines their X25519 private key with their peer's x25519 public key and then derives a shared symmetric key using HKDF-SHA256. The server only forwards envelopes and never learns the shared secret |
| Where (file, function, lines) | messaging_client.py, agree_key, lines 561-582; messaging_client.py, handle_envelope, lines 683-708 |

### SR4: Two clients can authenticate each other
> Each client can verify the identity of the other.

| | |
|---|---|
| How your design meets this | Each user's X25519 public key is signed using their Ed25519 signing key. The client ID is the SHA-256 hash of the Ed25519 public key. When a peer is looked up, the client recomputes the expected ID and verifies the signature on the X25519 public key before trusting it |
| Where (file, function, lines) | messaging_client.py, create_identity, lines 292-315; messaging_client.py, verify_contact_keys, lines 523-550; messaging_server.py, check_registration, lines 466-495 |

### SR5: Message confidentiality and integrity
> Message contents are confidential and their integrity is protected against both a network attacker and a curious server. Only the two clients, and not the server, can read or alter the message contents undetected.

| | |
|---|---|
| How your design meets this | Messages are encrypted and authenticated using AES-GCM under the shared peer key. A fresh, random nonce is generated for every message. The sender's client id, receiver's client id, and a sequence number are included as associated data, which allows for the detection of tampering attacks, redirection attacks and replay attacks. Replay protection is achieved through per-peer message counters/numbers |
| Where (file, function, lines) | messaging_client.py, send_message, lines 595-645; messaging_client.py, unprotect_message, lines 719-750 |

---

#### Generative AI Acknowledgement 
Name: Microsoft 365 Copilot, Publisher: Microsoft, URL: https://copilot.microsoft.com

Usage:
- Used to help explain cryptographic concepts further beyond the material given in lectures/labs to help me gain a better understanding of the theory behind the required security mechanisms only. (e.g. x25519 and Ed25519)
- Used to help proof-read the README.md and ATTACKS.md documentation files for grammar and to check my explanations were technically accurate.
---
