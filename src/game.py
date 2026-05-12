import os
import random
import time

GRID_SIZE = 20
NUM_GOLD = 8
NUM_BOTS = 3
GAME_TIME = 60


class Player:
    def __init__(self, name, symbol, x, y, is_bot=False):
        self.name = name
        self.symbol = symbol
        self.x = x
        self.y = y
        self.score = 0
        self.is_bot = is_bot

    def move(self, dx, dy):
        self.x = max(0, min(GRID_SIZE - 1, self.x + dx))
        self.y = max(0, min(GRID_SIZE - 1, self.y + dy))


class GoldMinerGame:
    def __init__(self):
        self.human = Player("Human", "H", GRID_SIZE // 2, GRID_SIZE // 2)
        self.bots = [
            Player(f"Bot{i + 1}", "B", random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1), True)
            for i in range(NUM_BOTS)
        ]
        self.gold = set()
        self.spawn_gold()

    def spawn_gold(self):
        while len(self.gold) < NUM_GOLD:
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            if (x, y) != (self.human.x, self.human.y):
                self.gold.add((x, y))

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def draw(self, time_left):
        self.clear_screen()

        print("=== GOLD MINER ===")
        print(f"Time left: {time_left}s")
        print(f"You: {self.human.score} | Bots: {sum(bot.score for bot in self.bots)}")
        print("Move with W/A/S/D, then press Enter. Q to quit.")
        print()

        grid = [["." for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

        for x, y in self.gold:
            grid[y][x] = "$"

        for bot in self.bots:
            grid[bot.y][bot.x] = bot.symbol

        grid[self.human.y][self.human.x] = self.human.symbol

        for row in grid:
            print(" ".join(row))

    def collect_gold(self, player):
        position = (player.x, player.y)
        if position in self.gold:
            self.gold.remove(position)
            player.score += 1
            self.spawn_gold()

    def move_bots(self):
        for bot in self.bots:
            if not self.gold:
                continue

            target = min(
                self.gold,
                key=lambda g: abs(g[0] - bot.x) + abs(g[1] - bot.y)
            )

            dx = 0
            dy = 0

            if target[0] > bot.x:
                dx = 1
            elif target[0] < bot.x:
                dx = -1
            elif target[1] > bot.y:
                dy = 1
            elif target[1] < bot.y:
                dy = -1

            bot.move(dx, dy)
            self.collect_gold(bot)

    def handle_input(self, command):
        command = command.lower()

        if command == "w":
            self.human.move(0, -1)
        elif command == "s":
            self.human.move(0, 1)
        elif command == "a":
            self.human.move(-1, 0)
        elif command == "d":
            self.human.move(1, 0)

        self.collect_gold(self.human)

    def run(self):
        start_time = time.time()

        while True:
            time_left = max(0, GAME_TIME - int(time.time() - start_time))

            self.draw(time_left)

            if time_left <= 0:
                break

            command = input("> ")

            if command.lower() == "q":
                break

            self.handle_input(command)
            self.move_bots()

        self.draw(0)
        print("\nGame over!")
        print(f"Final score: You {self.human.score} | Bots {sum(bot.score for bot in self.bots)}")


if __name__ == "__main__":
    game = GoldMinerGame()
    game.run()