import argparse
from messaging_client import * 
import messaging_client
import messaging_server

taken_message = {}

def request(method, path, body=None, authenticated=True):
    if path == "/send":
        taken_message["envelope"] = body

def replay_attack(insecure):
    #create 2 clients, bob and alice
    alice = messaging_client.MessagingClient(
        host="localhost",
        port=8443,
        state_path="alice.state",
        name="alice",
        insecure=insecure
    )
    bob = messaging_client.MessagingClient(
        host="localhost",
        port=8443,
        state_path="bob.state",
        name="bob",
        insecure=insecure)


    alice._request = request
    text = "send me £100"
    alice.send_message(bob.client_id, text)
    stolen_envelope = taken_message["envelope"]
    print("\nInsecure status =", insecure,"\n"),time.sleep(1)

    #capture_envelope = {
      #  "from": alice.client_id,
       # "to": bob.client_id,
       # "envelope-type": "r",
       # "sequence-number": 1,
       # "ciphertext": ciphertext,
        #"nonce": nonce}

    ######################################################################################
    #                       SYSTEM OUTPUT
    ######################################################################################
    
    print("******SENDING ORIGINAL MESSAGE******")
    bob.unprotect_message(stolen_envelope)
    print(f"message sent: '{text}'\n")

    #if insecure mode is on (True), attack will SUCCESS
    #if insecure mode is off (False), Attack will FAIL

    outputflag = True if insecure == False else False

    print(f"----- Trying a Replay Attempt [**Secure mode = {outputflag}**] -----")
    try:
      bob.unprotect_message(stolen_envelope)
      print("ATTACK SUCCEEDED!")
      print("replayed the previous message that was sent from Alice to Bob!")
    except SecurityError as e:
        print("ATTACK FAILED!")
        print(f"[Client's Response]: {e}\n")

    #---------------------------------------------------------------------------------#

if __name__ == "__main__":
    #taken from server main()
    parser = argparse.ArgumentParser(description="Messaging server")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--insecure", action="store_true", help="weaken security (Part 2)")

    args = parser.parse_args()
    replay_attack(args.insecure)