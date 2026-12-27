# Solution of 03-large-cube

This puzzle has 3 pieces, and its levels are 13-9.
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

1. pieces 1 and 2: up by 1
2. piece 1: left by 1
3. piece 2: down by 1
4. piece 1: left by 1
5. piece 1: up by 1
6. pieces 1 and 2: up by 1
7. pieces 1 and 2: front by 2
8. piece 2: right by 1
9. pieces 1 and 2: up by 1
10. pieces 1 and 2: back by 2
11. pieces 1 and 2: up by 1
12. pieces 1 and 2: right by 1
13. pieces 1 and 2: front, and out
14. piece 2: left by 1
15. piece 2: up by 1
16. piece 2: left by 1
17. piece 2: up by 1
18. piece 2: back by 1
19. piece 2: right by 1
20. piece 2: back by 1
21. piece 2: right by 1
22. piece 2: back, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
20000 20001 00001 00220 00000
11002 20111 20.12 0..22 00000
11202 111.2 2.1.2 220.2 22000
12202 1..02 1.102 222.2 22000
22222 12222 11202 11102 12222
```

</details>
