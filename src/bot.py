import json
import random
import sys
import time
import zmq

SERVER_IP = "127.0.0.1"
PORT = "5555"

BOT_ID = sys.argv[1] if len(sys.argv) > 1 else "Bot1"


def send(socket, message):
    socket.send_string(json.dumps(message))
    return json.loads(socket.recv_string())


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(f"tcp://{SERVER_IP}:{PORT}")

    send(socket, {
        "type": "join",
        "player_id": BOT_ID,
        "symbol": "B"
    })

    print(f"{BOT_ID} connected.")

    while True:
        direction = random.choice(["w", "a", "s", "d"])

        state = send(socket, {
            "type": "move",
            "player_id": BOT_ID,
            "direction": direction
        })

        if state.get("game_over"):
            print("Game over. Bot stopping.")
            break

        time.sleep(1)


if __name__ == "__main__":
    main()