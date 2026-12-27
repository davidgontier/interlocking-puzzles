include <puzzlecad.scad>

// Piece 1
piece1 = ["xxx.|..xx|...x", "x....|....|...x", "x....|....|...."];

// Piece 2
piece2 = ["..x.|xxxx|xx..|x...", "..x.|x...|x...|....", "..x.|....|...."];

// Piece 3
//piece3  = ["....|x..x|x.xx|xxxx", "....|....|x...|x.x.", "x...|x...|x...|....", "xxxx|...x|x...|...."];

piece3_1 = ["xxxx|x...", "...x|x{connect=mz+}..."];
piece3_2 = ["xxx.|x...|xx..|xxx.", "xx..|....|x...|....", ".x{connect=fx+}..|....|....|....", ".x..|....|....|...."];


//Piece 4
//piece4 = ["....|...x|xxxx|xx..", "....|...x|...x|x...", "....|...x|...x|x...", "...x|..xx|x...|x..."];

piece4_1 = [".xxx|xxxx|x...", "...x{connect=fz+}|x...|...."];
piece4_2 = ["x..x|xxxx", "...x{connect=mz+}|...x"];


burr_plate([piece4_2], $burr_scale = 15, $burr_bevel = 1.0, $burr_inset = 0.08, $joint_inset = 0.05);