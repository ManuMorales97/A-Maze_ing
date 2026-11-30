from mazegen import MazeGenerator

gen = MazeGenerator(width=4, height=3, seed=42)
gen.generate()
print(gen.exit)                         # (3, 2)
print(len(gen.grid), len(gen.grid[0]))  # 3 4
print(gen.grid[0][0])                   # 15
print(gen.seed)                         # 42
gen.generate()
print(gen.seed)                         # otro número distinto
gen.generate(seed=42)
print(gen.seed)                         # 42 otra vez

try:
    MazeGenerator(width=0, height=3)
except ValueError as error:
    print("ValueError:", error)

try:
    MazeGenerator(width=4, height=3, entry=(1, 1), exit_=(1, 1))
except ValueError as error:
    print("ValueError:", error)

try:
    MazeGenerator(width=4, height=3, exit_=(4, 0))
except ValueError as error:
    print("ValueError:", error)