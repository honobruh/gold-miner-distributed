import json
import os
import zmq

GRID_SIZE = 20
SERVER_IP = "127.0.0.1"
PORT = "5555"

PLAYER_ID = "Human"
SYMBOL = "H"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def draw(state):
    clear_screen()

    print("=== DISTRIBUTED GOLD MINER ===")
    print(f"Time left: {state['time_left']}s")
    print("Move with W/A/S/D, then press Enter. Q to quit.")
    print()

    grid = [["." for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

    for x, y in state["gold"]:
        grid[y][x] = "$"

    for player in state["players"]:
        grid[player["y"]][player["x"]] = player["symbol"]

    for row in grid:
        print(" ".join(row))

    print()
    for player in state["players"]:
        print(f"{player['id']}: {player['score']}")


def send(socket, message):
    socket.send_string(json.dumps(message))
    return json.loads(socket.recv_string())


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(f"tcp://{SERVER_IP}:{PORT}")

    state = send(socket, {
        "type": "join",
        "player_id": PLAYER_ID,
        "symbol": SYMBOL
    })

    while True:
        draw(state)
        
        if state.get("game_over"):
            print("\nGame over!")
            input("Press Enter to exit...")
            break

        command = input("> ").lower()

        if command == "q":
            break

        if command in ["w", "a", "s", "d"]:
            state = send(socket, {
                "type": "move",
                "player_id": PLAYER_ID,
                "direction": command
            })
        else:
            state = send(socket, {
                "type": "state",
                "player_id": PLAYER_ID
            })


if __name__ == "__main__":
    main()