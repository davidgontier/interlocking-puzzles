include <puzzlecad.scad>

piece1 = ["..xx|xxxx|x..x|x...", ".xx.|.xxx|x...|....", ".xx.|...x|x..x|....", "....|....|..xx|...."];
piece1_1 = ["xx{connect=mz+}x{connect=fx+}|x..|x..", "...|x..|...", "...|x..|..."];
piece1_2 = ["xx|xx|.x{connect=fx+}", "..|x{connect=fy+}x{connect=fx+}"];
piece1_3 = ["..x|.xx|.x{connect=mz+}.|x{connect=mz+}x{connect=mz+}x", "..x"];

//////////////////////////////////
piece2_1 = ["xxxx|x...|x...|xx..","x..x|....|....|.x{connect=mz+}.."];
piece2_2 = ["xx|.x","..|.x{connect=fx+}"];

///////////////////////////////////
piece3 = ["xxx.|x...|xxxx|xxx.", "..x.|....|....|.xx.", "xxx.|.xxx|...x|....", "xx..|x...|x...|...."];
piece3_1 = ["xxx{connect=mz+}.|x...|xxxx|xxx.", "....|....|....|.xx."];
piece3_2 = ["xx.|xx{connect=mz+}x{connect=mz+}|..x{connect=fy+}", "x..|...", "x..|...|..."];
piece3_3 = ["x{connect=fz-}x{connect=fz-}x", "..x"];

burr_plate([piece3_3], $burr_scale = 12, $burr_bevel = 0.5, $burr_inset = 0.05, $joint_inset = 0.05);




