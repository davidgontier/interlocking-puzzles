include <puzzlecad.scad>

////////////////////////////////////////////
// This is interlocking #3 by David Gontier
// Created on March 26 2020
// 
// This is a 5x5x5 burr puzzle with 3 pieces.
// This code uses puzzlecad by asiegel : https://www.thingiverse.com/thing:3198014
////////////////////////////////////////////


piece1 = [".xxxx|.xxx.|xxxx.|xx..x|xxxxx", "..xx.|.x...|.x...|x....|xxxxx", "...x.|.....|.....|..x..|..xxx", "...x.|...x.|...x.|.....|..xxx", "....|....|...x.|...x.|...."];

piece1_1 = [".xx{connect=mz+}x{connect=mz+}x|.xxx.|xxxx.|xx..x|xxxx{connect=mz+}x", ".....|.x...|.x...|x....|xxx{connect=mz+}.x{connect=mz+}"];
piece1_2 = ["x{connect=fx-}xx.|..x.|..xx|...x", "x{connect=fx-}"];
piece1_3 = [".x{connect=fx-}x|x{connect=fx-}xx|.x{connect=fx-}x", "...|...|.x."];


//////////////////////////////////////////////

piece2 = [".xxx.|xxx..|xx...|x....|x....", "..xx.|..x..|x....|x....|.....", ".....|..xx.|.xx..|x....|.....",".....|...x.|...x.|.....|.....|", ".....|...xx|....x|.....|....." ];

piece2_1 = [".xxx.|xxx..|xx...|x....|x....", "..xx.|..x{connect=mz+}..|x....|x....|.....", ".....|.....|.....|x....|....."];
piece2_2 = [".x{connect=fz-}x{connect=mz+}|xx."];
piece2_3 = ["xx|x{connect=fy+}.", ".x|x."];

/////////////////////////////////////////////

piece3 = ["xxxxx|xxxx.|xxxx.|x.xx.|.....|", "xx..x|.....|.....|...x.|...x.", "xxx.x|x..x.|x....|.....|...x.", "xx..x|x..xx|...xx|.....|.....", "x....|...xx|..xxx|.xx..|xx..."];

piece3_1 = ["xxxxx|xxxx.|x.x..|x{connect=mz+}....|xxxx.", "x.xx.|x....|x{connect=mz+}....|.....|...x{connect=fx+}.", "x.x..|x....|.....|.....|...x{connect=fx+}.", "x....|.....|.....|.....|....."];


piece3_2 = [".xxx{connect=fx+}|xx..|x...", ".xx{connect=fx+}"];
piece3_3 = ["..x{connect=mz+}x{connect=mz+}|..xx|.xx.|xx..|x...", "....|..xx", "....|...x"];


// &joint_inset = 0.05 works very nicely for me. I recommend this setting.
burr_plate([piece1], $burr_scale = 12, $burr_bevel = 0.5, $burr_inset = 0.05, $joint_inset = 0.05);

// For some reason, the piece3_1 only compiles with burr_level = 0...
//burr_plate([piece3_1], $burr_scale = 12, $burr_bevel = 0, $burr_inset = 0.0, $joint_inset = 0.0);