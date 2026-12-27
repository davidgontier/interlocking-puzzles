# Solution of 01-printable

This puzzle has 4 pieces, and its levels are 5-1-1.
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

1. pieces 1 and 2 and 3: right by 1
2. piece 3: down by 1
3. piece 1: back by 1
4. pieces 1 and 2: left by 1
5. piece 1: back, and out
6. piece 2: right, and out
7. piece 3: down, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
1322 3322 3311 1111
1121 1.21 1311 1111
0000 0022 03.0 0000
0000 0022 3322 0000
```

</details>
