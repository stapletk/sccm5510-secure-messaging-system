# Attacks

<!--
Complete one block per attack. Replace every ___ and every <...> with your own
answer. 

Each attack must target a DIFFERENT security requirement (SR1-SR5), and must
run in both modes:
  python3 <your_attack>.py              (normal mode: the attack should FAIL)
  python3 <your_attack>.py --insecure   (insecure mode: the attack should SUCCEED)

Running against --insecure is how you show the defence is doing the work: the
same attack that fails normally succeeds once the defence is weakened. Your
script should print clearly whether the attack succeeded or failed.
-->

---

## Attack 1: Replay Attack

| | |
|---|---|
| Security requirement targeted | SR5 (Message Confidentiality & Integrity) - My design prevents replayed messages by detecting duplicate sequence numbers and rejecting previously seen messages. |
| What the attacker achieves | Captures legitimate sent message and then tries to resend this same message to the recipient so they receive it twice |
| What the attacker can do (under the threat model) | Observe, record and inject traffic between clients and server. Attacker captures a legitimate envelope and replays it |

**Running the attack**

```
python3 attack_replay.py
python3 attack_replay.py --insecure
```

Any set-up (which programs to start first, and in what order), or "None": None

**Expected output**
- Normal mode (attack fails):
   Insecure status = False 
   ******SENDING ORIGINAL MESSAGE******
   message sent: 'send me £100'
   ----- Trying a Replay Attempt [**Secure mode = True**] -----
   ATTACK FAILED!
   [Client's Response]: REplay attack!!, Rejected Incoming duplicate Message!!
- Insecure mode (attack succeeds):
    Insecure status = True 
    ******SENDING ORIGINAL MESSAGE******
    message sent: 'send me £100'
    ----- Trying a Replay Attempt [**Secure mode = False**] -----
    ATTACK SUCCEEDED!
    replayed the previous message that was sent from Alice to Bob!

**Defence**

| | |
|---|---|
| What stops the attack in normal mode? | recipient has a last seen sequence number with each peer. If the incoming message has a duplicate or previously seen number, then messages are rejected. As this prevents a captured message being resent and accepted again. |
| Where (file, function, lines) | messaging_client.py → unprotect_message() → Replay protection check: if received_msg_number <= last_msg_number: raise SecurityError(...) |
| What `--insecure` changes to let the attack through | The replay protection check is skipped entirely (wrapped in: if not self.insecure). So, duplicates sequence numbers are always accepted and the replayed message is accepted a second time |

---

## Attack 2: Impersonation Attack

| | |
|---|---|
| Security requirement targeted | SR2 (The server can authenticate a client) - A user must not be able to make requests acting as another user. |
| What the attacker achieves | Mallory tries to send a message from "Alice" |
| What the attacker can do (under the threat model) | Send forged message requests to the server. Mallory forges the envelope "from" field so that it contains Alice's clientID instead of her own ID |

**Running the attack**

```
python3 attack_impersonation.py
python3 attack_impersonation.py --insecure
```

Any set-up (which programs to start first, and in what order), or "None": None

**Expected output**
- Normal mode (attack fails): ----- Trying an Impersonation Attempt [**Secure mode = True**] -----
Attack FAILED!
Caller = 'Mallory' and Envelope from='Alice', do NOT match!
[messaging_server response:]: server detected impersonation
- Insecure mode (attack succeeds): ----- Trying an Impersonation Attempt [**Secure mode = False**] -----
Attack SUCCEEDED!
Mallory successfully impersonated Alice!
Mallory sent a message to Bob posing as 'Alice'

**Defence**

| | |
|---|---|
| What stops the attack in normal mode? | The server checks that the caller of the message matches the sender or "from" in the message envelope. If the identities do NOT match, the request is rejected and the forged envelope is not accepted. |
| Where (file, function, lines) | messaging_server.py → check_envelope() → protection check: if envelope.get("from") != caller: raise APIError(403) |
| What `--insecure` changes to let the attack through | Sender verification check is wrapped inside (if not INSECURE:). In insecure mode, the server no longer checks whether the authenticated caller matches the "from" field in the envelope. This allows Mallory to impersonate Alice successfully |
