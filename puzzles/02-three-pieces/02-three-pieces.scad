include <puzzlecad.scad>

// Interlocking_printable_2 by David Gontier
burr_plate([
    ["xxxx|x...|x...|xx..","x..x|....|....|.x..", "....|....|.xx.|.x..", "....|....|..x.|...."],
    [".xxx|...x|....|xxxx", "...x|..xx|x...|xx.x", "....|..xx|x..x|xx.x", "....|.xx.|....|.x.."],
    ["..xx|xxxx|x..x|x...", ".xx.|.xxx|x...|....", ".xx.|...x|x..x|....", "....|....|..xx|...." ]
    ], $burr_scale = 13, $burr_bevel = 1.3, $unit_beveled = true);
$plate_width = 120;
$plate_depth = 120;
