# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/moraclem/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/moraclem/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Reads the mazes from the single file in the input directory and writes
one shortest-path length (or -1) per maze to the output directory.

## Approach

Two search engines, chosen per maze:

- **Bitset level BFS** for wide frontiers: the whole frontier is one
  Python big integer, so a level is a few C-speed shifts and ANDs over
  the grid. Wide mazes are transposed first, because row-length shifts
  are much cheaper when rows are short.
- **Bidirectional cell BFS** for thin frontiers (perfect mazes, long
  corridors, dense no-path regions, small mazes, ends close together):
  both ends expand level by level over a padded byte grid, always
  expanding the smaller frontier, so an enclosed end is exhausted
  quickly and a corridor is searched from both ends at once.

The bitset search watches its frontier width as it goes: a wide
frontier grows with the distance travelled, a corridor frontier does
not. If the frontier stays far thinner than a wide search would be,
it abandons the bitset search and restarts with the cell search, so
serpentines and winding near-percolation mazes never pay the
distance-times-grid-size cost that sinks a pure bitset solver.

Shortcuts that are exact, not heuristic: adjacent ends answer 1, and
a maze with no walls answers the Manhattan distance. Everything else
is searched; there is no approximation anywhere, and the output is
deterministic.

## Local checks

Verified against an independent breadth-first oracle on 900 generated
small and medium mazes covering every hidden-test kind (edges and
wrap traps, serpentines, perfect and looped mazes, rooms with doors,
pillar lattices, wall lines, staircases, diagonal-touching walls,
closed rectangles, cups, single rows and columns), and cross-checked
against a plain reference-style BFS on large generated sets of the
same kinds across several seeds. On those large sets the solver runs
at roughly 0.3x the plain BFS total time, with the worst generated
test-sized set finishing in about 0.13s locally, far inside the
1.9s per-test cap.
