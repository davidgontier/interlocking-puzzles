# Solution of 07-printable

This puzzle has 4 pieces, and its levels are 7-1-4.
To build the puzzle, read the moves from the last one to the first one.

The pieces are numbered from 0, from left to right in the second picture. In the
pictures, *right* goes to the lower right, *left* to the upper left, *back* to the
upper right, and *front* to the lower left.

![Assembled puzzle](cube.png)

![Pieces](pieces.png)

<details>
<summary><b>Show the solution</b></summary>

![Solution](solution.gif)

1. piece 1: front by 1
2. piece 1: right by 1
3. piece 1: front by 1
4. piece 2: down by 1
5. pieces 1 and 3: front by 2
6. pieces 1 and 3: up by 1
7. pieces 1 and 3: left, and out
8. piece 2: down, and out
9. piece 3: front by 1
10. piece 3: right by 1
11. piece 3: down by 1
12. piece 3: front, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
1131 1331 3331 3331
1131 1..1 1.11 1111
0030 0.00 0220 0000
0030 0230 0230 0330
```

</details>
