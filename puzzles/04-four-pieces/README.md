# Solution of 04-four-pieces

This puzzle has 4 pieces, and its levels are 9-4-6.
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

1. pieces 1 and 2 and 3: front by 1
2. pieces 1 and 2 and 3: right by 1
3. piece 3: up by 1
4. piece 1: right by 1
5. piece 3: back by 1
6. piece 1: down by 1
7. pieces 1 and 3: right by 1
8. pieces 1 and 2 and 3: front by 1
9. pieces 1 and 2 and 3: right, and out
10. piece 2: right by 1
11. pieces 2 and 3: down by 1
12. piece 2: back by 1
13. piece 2: down, and out
14. piece 3: front by 1
15. piece 3: right by 1
16. piece 3: down by 1
17. piece 3: right by 1
18. piece 3: back by 1
19. piece 3: right, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
2233 2222 2321 3322
2003 00.1 0.11 0332
2203 2..1 1111 0332
2133 2133 2132 0332
```

</details>
