# Solution of 06-four-pieces

This puzzle has 4 pieces, and its levels are 12-2-2.
To build the puzzle, read the moves from the last one to the first one.

The pieces are numbered from 0, from left to right in the second picture. In the
pictures, *right* goes to the lower right, *left* to the upper left, *back* to the
upper right, and *front* to the lower left.

![Assembled puzzle](cube.png)

![Pieces](pieces.png)

<details>
<summary><b>Show the solution</b></summary>

![Solution](solution.gif)

1. piece 1: up by 1
2. pieces 2 and 3: back by 1
3. piece 1: right by 1
4. pieces 2 and 3: back by 1
5. piece 1: down by 1
6. pieces 2 and 3: up by 1
7. piece 1: left by 1
8. piece 2: front by 1
9. piece 2: up by 1
10. piece 1: right by 1
11. piece 3: down by 1
12. piece 2: right, and out
13. piece 1: up by 1
14. piece 1: right, and out
15. piece 3: left by 1
16. piece 3: back, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
0003 0023 0123 3333
3300 31.0 3122 3023
0002 01.2 3..3 3023
1112 0112 0002 3022
```

</details>
