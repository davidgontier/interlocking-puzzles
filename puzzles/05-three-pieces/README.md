# Solution of 05-three-pieces

This puzzle has 3 pieces, and its levels are 15-2.
To build the puzzle, read the moves from the last one to the first one.

The pieces are numbered from 0, from left to right in the second picture. In the
pictures, *right* goes to the lower right, *left* to the upper left, *back* to the
upper right, and *front* to the lower left.

![Assembled puzzle](cube.png)

![Pieces](pieces.png)

<details>
<summary><b>Show the solution</b></summary>

![Solution](solution.gif)

1. piece 1: left by 1
2. piece 2: back by 1
3. piece 2: down by 1
4. piece 2: back by 1
5. pieces 1 and 2: left by 1
6. piece 2: down by 1
7. piece 2: front by 1
8. piece 1: down by 3
9. piece 1: back by 1
10. pieces 1 and 2: back by 1
11. pieces 1 and 2: up by 1
12. pieces 1 and 2: right by 1
13. piece 1: up by 2
14. piece 1: back by 1
15. piece 1: left, and out
16. piece 2: left by 2
17. piece 2: back, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
1200 1200 1200 0222
1200 0..1 11.0 0022
1200 0..1 1111 0222
0002 0002 0002 0002
```

</details>
