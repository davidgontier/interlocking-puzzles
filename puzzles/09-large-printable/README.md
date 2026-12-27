# Solution of 09-large-printable

This puzzle has 4 pieces, and its levels are 13-3-5.
To build the puzzle, read the moves from the last one to the first one.

The pieces are numbered from 0, from left to right in the second picture. In the
pictures, *right* goes to the lower right, *left* to the upper left, *back* to the
upper right, and *front* to the lower left.

![Assembled puzzle](cube.png)

![Pieces](pieces.png)

<details>
<summary><b>Show the solution</b></summary>

![Solution](solution.gif)

1. pieces 1 and 2 and 3: back by 1
2. pieces 1 and 3: down by 1
3. pieces 1 and 2 and 3: back by 1
4. piece 2: up by 1
5. pieces 1 and 3: front by 1
6. pieces 1 and 2 and 3: up by 1
7. pieces 1 and 3: front by 1
8. piece 2: down by 2
9. pieces 1 and 2 and 3: back by 1
10. pieces 1 and 3: down by 1
11. pieces 1 and 2 and 3: back by 1
12. piece 2: up by 1
13. piece 2: back, and out
14. piece 1: right by 2
15. piece 1: up by 1
16. piece 1: front, and out
17. piece 3: front by 1
18. piece 3: up by 2
19. piece 3: back by 1
20. piece 3: left by 2
21. piece 3: back, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
33331 12231 33331 12231 33331
11111 12231 12..1 12211 12111
00000 00030 00030 0...0 02000
02030 0..30 0...0 02..0 02220
02330 02330 02330 02330 02220
```

</details>
