# Solution of 08-large-cube

This puzzle has 3 pieces, and its levels are 22-5.
To build the puzzle, read the moves from the last one to the first one.

The pieces are numbered from 0, from left to right in the second picture. In the
pictures, *right* goes to the lower right, *left* to the upper left, *back* to the
upper right, and *front* to the lower left.

![Assembled puzzle](cube.png)

![Pieces](pieces.png)

<details>
<summary><b>Show the solution</b></summary>

![Solution](solution.gif)

1. pieces 1 and 2: down by 1
2. piece 2: right by 1
3. piece 2: front by 1
4. pieces 1 and 2: down by 1
5. piece 2: right by 1
6. pieces 1 and 2: right by 1
7. piece 1: down by 1
8. piece 2: up by 1
9. piece 2: front by 1
10. piece 2: left by 1
11. piece 1: up by 1
12. pieces 1 and 2: left by 1
13. pieces 1 and 2: back by 1
14. piece 1: down by 1
15. pieces 1 and 2: back by 1
16. pieces 1 and 2: left by 1
17. piece 2: down by 1
18. pieces 1 and 2: back by 1
19. piece 1: down by 1
20. piece 1: left by 1
21. piece 1: down by 1
22. piece 1: left, and out
23. piece 2: front by 1
24. piece 2: up by 1
25. piece 2: right by 1
26. piece 2: front by 1
27. piece 2: down, and out

The puzzle, with one digit per cell (layers from bottom to top):

```text
22222 11112 11002 12002 12222
02222 22.11 2...2 110.2 11122
02222 22.01 12..2 1.0.2 10112
00220 20002 12022 1.012 00111
00200 00001 11011 10012 00122
```

</details>
