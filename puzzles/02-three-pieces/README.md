# Solution of 02-three-pieces

This puzzle has 3 pieces, and its levels are 10-4.
To build the puzzle, read the moves from the last one to the first one.

The pieces are numbered from 0, from left to right in the second picture. In the
pictures, *right* goes to the lower right, *left* to the upper left, *back* to the
upper right, and *front* to the lower left.

![Assembled puzzle](cube.png)

![Pieces](pieces.png)

<img src="photo-cube.jpg" width="350">

<img src="photo-pieces.jpg" width="350">

<details>
<summary><b>Show the solution</b></summary>

![Solution](solution.gif)

1. piece 1: left by 1
2. pieces 1 and 2: up by 1
3. piece 2: right by 2
4. piece 1: down by 2
5. piece 1: back by 1
6. piece 1: down by 1
7. piece 2: left by 2
8. pieces 1 and 2: up by 1
9. piece 2: back by 1
10. piece 2: up, and out
11. piece 1: front by 1
12. piece 1: up by 2
13. piece 1: front by 1
14. piece 1: left, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
1100 0000 0220 0222
1002 2000 0.11 2222
1002 2220 0.10 1112
1122 1222 1200 1222
```

</details>
