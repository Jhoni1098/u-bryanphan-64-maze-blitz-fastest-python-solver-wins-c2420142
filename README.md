# 64-Maze Blitz: Fastest Python Solver Wins

[![Make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Jhoni1098/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Jhoni1098/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

`main.py` reads the batch of mazes from the sole `/input/<id>.in` file and
writes one answer per maze to `/output/<id>.out`: the fewest 4-directional
steps from `S` to `E`, or `-1` if unreachable. With no `/input` file it
falls back to stdin/stdout, so the listing's sample check works too.

Approach: bitset breadth-first search on Python big integers. Each maze
becomes one integer with one bit per cell (the newline at each row end is a
zero bit, so left/right shifts cannot wrap into the next row). The open-cell
mask is built in C by translating the grid bytes to `0`/`1` and parsing them
as a binary integer. Each BFS layer is then four big-int shifts plus a few
AND/OR operations, expanding the whole frontier at once in C regardless of
its size; the search stops the layer the frontier reaches `E`, and an empty
frontier means unreachable. If the frontier is still only a few cells wide
after 64 layers (a one-cell-wide serpentine or perfect-maze corridor, where
a full-width big-int operation per step is wasteful), the search hands over
to a plain flat-array BFS seeded with the current frontier and distance,
which costs per visited cell instead of per layer.

Verified against the kit's three public examples (brief, edges, practice)
and against a plain queue BFS on over a thousand random mazes.
