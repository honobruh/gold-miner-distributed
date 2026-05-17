import json
import os
import zmq

GRID_SIZE = 20
SERVER_IP = "127.0.0.1"
PORT = "5555"

PLAYER_ID = "Human"
SYMBOL = "H"


def clear_screen():
    # clear terminal screen for a redraw
    os.system("cls" if os.name == "nt" else "clear")


def draw(state):
    clear_screen()
    # draw current game state in the terminal
    print("=== DISTRIBUTED GOLD MINER ===")
    print(f"Time left: {state['time_left']}s")
    print("Move with W/A/S/D, then press Enter. Q to quit.")
    print()

    # create empty game grid
    grid = [["." for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

    # place gold on the grid
    for x, y in state["gold"]:
        grid[y][x] = "$"

    # place players on the grid
    for player in state["players"]:
        grid[player["y"]][player["x"]] = player["symbol"]

    # print grid rows
    for row in grid:
        print(" ".join(row))

    print()
    for player in state["players"]:
        print(f"{player['id']}: {player['score']}")


def send(socket, message):
    # send message to server and receieve response
    socket.send_string(json.dumps(message))
    return json.loads(socket.recv_string())


def main():
    # create ZeroMQ request socket
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    # connect to game server
    socket.connect(f"tcp://{SERVER_IP}:{PORT}")

    # send join request
    state = send(socket, {
        "type": "join",
        "player_id": PLAYER_ID,
        "symbol": SYMBOL
    })

    # main gameplay loop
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