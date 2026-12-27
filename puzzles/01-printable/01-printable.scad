include <puzzlecad.scad>

// Interlocking_printable_1 by David Gontier
burr_plate([
    ["xxxx|xx..|x..x|xxxx","xx..|xx..|x...|x..x"],
    ["xx.|.x.|.xx|.xx","xx.|.x.|...|.xx"],
    ["xxxx|x.xx|x..x|xx.x","x.xx|x.xx|x..x|x..x"],
    ["xxx|x..|x..|x..","xx.|...|...|x.."]
    ], $burr_scale = 13, $burr_bevel = 1.3, $unit_beveled = true);
$plate_width = 210;
$plate_depth = 60;
