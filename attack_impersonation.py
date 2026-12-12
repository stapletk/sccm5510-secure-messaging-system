#attack_impersonation.py

import messaging_client
import messaging_server
import os
import argparse

#ATTACK 2 - IMPERSONATION ATTACK -------------------------------------------------------------------------------------------#
#create malicious client (Mallory)
# mallor ysends message from:  "Alice" | To: Bob
# in secure mode: server detects from != caller --> Attack failed output --> no message delivered to bob
# in insecure mode: server skips this validation check --> Attack Successful, bob receives message thinking its from alice

def impersonation_attack(insecure):

    messaging_server.INSECURE = insecure

    alice = messaging_client.MessagingClient(
        host="localhost",port=8443,state_path="alice.state",name="alice",insecure=insecure
    )

    bob = messaging_client.MessagingClient(
        host="localhost",port=8443,state_path="bob.state",name="bob",insecure=insecure
    )

    mallory = messaging_client.MessagingClient(
        host="localhost",port=8443,state_path="mallory.state",name="mallory",insecure=insecure
    )

    nonce = os.urandom(12)

    forged_envelope = {
        "from": alice.client_id,
        "to": bob.client_id,
        "message-type": "type-regular",
        "nonce": messaging_client.b64e(nonce)
    }

    outputflag = True if insecure == False else False

    print(f"----- Trying an Impersonation Attempt [**Secure mode = {outputflag}**] -----")
    try:
        messaging_server.check_envelope(mallory.client_id, forged_envelope)
        print("Attack SUCCEEDED!")
        print("Mallory successfully impersonated Alice!\nMallory sent a message to Bob posing as 'Alice'")
    except messaging_server.APIError as e:
        print("Attack FAILED!")
        print("Caller = 'Mallory' and Envelope from='Alice', do NOT match!")
        print(f"[messaging_server response:]: {e}")



if __name__ == "__main__":
    #impersonation_attack(True)
    #impersonation_attack(False)
    
    #took from server code: allow --insecure argument
    parser = argparse.ArgumentParser(description="Messaging server")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--insecure", action="store_true", help="weaken security (Part 2)")

    args = parser.parse_args()
    impersonation_attack(args.insecure)
