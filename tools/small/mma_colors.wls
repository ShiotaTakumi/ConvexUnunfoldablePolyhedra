#!/usr/bin/env wolframscript
(* The colour of a face under Mathematica's default lights, as a table.

   Usage:  wolframscript -file tools/small/mma_colors.wls > python/durer/mma_colors.txt

   The default lights of Graphics3D (Lighting -> Automatic) are fixed to the screen, so the colour of
   a flat face depends only on its direction as seen on the screen. A white sphere is drawn with these
   lights in a parallel projection, and the colour at the point whose outward normal has screen
   components (nx, ny) is read for nx, ny = -1, ..., 1 in 25 steps (rows from ny = 1 down, each row
   from nx = -1; outside the disc, the colour at the rim in that direction). The output is one line
   of 625 colours, six hexadecimal digits each. python/durer/viewer.py puts it into the HTML viewer. *)

g = Graphics3D[{EdgeForm[], Sphere[{0, 0, 0}, 1, PlotPoints -> 200]},
   Boxed -> False, ViewProjection -> "Orthographic", ViewPoint -> {0, 0, 10}, ViewVertical -> {0, 1, 0},
   PlotRange -> {{-1, 1}, {-1, 1}, {-1, 1}}, PlotRangePadding -> None, ImagePadding -> None,
   ImageMargins -> 0, Background -> White, ImageSize -> 401];
data = ImageData[Rasterize[g, ImageResolution -> 144], "Byte"];
n = Length[data]; r = (n - 1)/2.;
cells = 25;
hex[c_] := StringJoin[IntegerString[#, 16, 2] & /@ Take[c, 3]];
table = Table[
   Module[{nx = -1 + 2 i/(cells - 1), ny = 1 - 2 j/(cells - 1), len},
    len = Sqrt[nx^2 + ny^2];
    If[len > 0.97, {nx, ny} = {nx, ny}/len*0.97];
    hex[data[[Round[r - ny r] + 1, Round[r + nx r] + 1]]]],
   {j, 0, cells - 1}, {i, 0, cells - 1}];
Print[StringJoin[Flatten[table]]];
