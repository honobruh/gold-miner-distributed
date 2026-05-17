import json
import random
import time
import zmq

GRID_SIZE = 20
NUM_GOLD = 8
GAME_TIME = 60
PORT = "5555"


class GameServer:
    def __init__(self):
        # dictionary storing connected players
        self.players = {}
        # set gold positions on the map
        self.gold = set()
        # record the game start time
        self.start_time = time.time()
        self.spawn_gold()

        # cretae ZeroMQ reply socket for client communication
        context = zmq.Context()
        self.socket = context.socket(zmq.REP)
        # bind server to configured port
        self.socket.bind(f"tcp://*:{PORT}")

        print(f"Server running on port {PORT}")

    def spawn_gold(self):
        # function that spawns gold randomly on the map until the required amount of gold exists
        while len(self.gold) < NUM_GOLD:
            self.gold.add((
                random.randint(0, GRID_SIZE - 1),
                random.randint(0, GRID_SIZE - 1)
            ))

    def register_player(self, player_id, symbol):
        # function that registers a new player if they are not already connected
        if player_id not in self.players:
            self.players[player_id] = {
                "id": player_id,
                "symbol": symbol,
                # random starting position 
                "x": random.randint(0, GRID_SIZE - 1),
                "y": random.randint(0, GRID_SIZE - 1),
                "score": 0
            }
            print(f"Registered {player_id}")

    def move_player(self, player_id, direction):
        # move a player in a the requested direction, also checks for gold collection
        if player_id not in self.players:
            return

        moves = {
            "w": (0, -1),
            "s": (0, 1),
            "a": (-1, 0),
            "d": (1, 0)
        }

        if direction not in moves:
            return

        dx, dy = moves[direction]
        player = self.players[player_id]

        # keep player movement within the map
        player["x"] = max(0, min(GRID_SIZE - 1, player["x"] + dx))
        player["y"] = max(0, min(GRID_SIZE - 1, player["y"] + dy))

        # current player position
        pos = (player["x"], player["y"])

        # check if player collected gold and if true increase score
        if pos in self.gold:
            self.gold.remove(pos)
            player["score"] += 1
            self.spawn_gold()

    def get_state(self):
        # function that returns the authoritative game state
        time_left = max(0, GAME_TIME - int(time.time() - self.start_time))

        return {
        "time_left": time_left,
         "game_over": time_left <= 0,
         "players": list(self.players.values()),
         "gold": list(self.gold)
    }

    def run(self):
        # main server loop
        while True:
            # receives incoming messages from the client
            message = json.loads(self.socket.recv_string())
            print("Received:", message)
            
            #simulate lag
            time.sleep(random.uniform(0.1, 0.5))
            
            # simulate packet loss by ignoring some requests
            if random.random() < 0.1:
                print("Simulated packet loss")
                self.socket.send_string(json.dumps(self.get_state()))
                continue

            # handle player joining and game ending
            if message["type"] == "join":
                self.register_player(message["player_id"], message["symbol"])

            elif message["type"] == "move":
                if not self.get_state()["game_over"]:
                     self.move_player(message["player_id"], message["direction"])

            elif message["type"] == "state":
                pass

            self.socket.send_string(json.dumps(self.get_state()))


if __name__ == "__main__":
    GameServer().run()