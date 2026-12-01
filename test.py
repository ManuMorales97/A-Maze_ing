from mazegen import MazeGenerator
from mazegen.maze import E, S

def draw(Grid):
    w = len(Grid[0])
    print("+" + "---+" * w)
    for row in Grid:
        line = "|"
        below = "+"
        for cell in row:
            line += "   " + ("|" if cell & E else " ")
            below += ("---" if cell & S else "   ") + "+"
        print(line)
        print(below)

gen = MazeGenerator(width=8, height=4, seed=7)
gen.generate()
draw(gen.grid)