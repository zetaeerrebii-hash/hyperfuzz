S={
1:("board-formed concrete with pores and rusty rebar, folded zinc-lead sheet wing, brick edges, rusted IPE beam, terracotta and glass-block cubes","heathland at dawn","floating cubes cast real shadows"),
2:("each element a different material side by side: Cor-ten, travertine, black basalt, charred timber, galvanised steel, red brick, riveted rusted lattice tower","gravel river plain in an Alpine valley","the rock on top is a real mountain piece with a dwarf pine, floating"),
3:("stacked layers: split limestone, red brick, weathered oak beams, rusted steel mesh, Carrara marble slabs, green-edged glass","pale stone quarry floor with puddles","one marble slab floats a hand above the others"),
4:("sawn sandstone wall with crisp square windows, flame-cut steel plate bars, sawn granite slices","dry stone plateau","a cut slice hovers above the cut with stone dust in the air"),
5:("white lime render grid bordered by patinated green copper frames, folded lead diagonals, slate reveals","windswept salt marsh with reeds","copper borders hover a few cm off the wall"),
6:("board-formed concrete and wet basalt bands, tilted rusted Cor-ten blocks, zinc window reveals","sloping alpine meadow","the clouds are floating stone fragments"),
7:("perforated rusted steel and terracotta breeze-block screens, rammed-earth wall, grey larch louvres","pine forest clearing","light shafts through the screens are solid and cast shadows"),
8:("compressed towers of blue engineering brick and compacted concrete, crumpled galvanised sheet between them","valley floor between dark hills","joints bulge as if squeezed by an invisible press"),
9:("grey brick facade, rotated grid of riveted rusted steel I-beams with granite and dark glass panels","flat river delta with shallow water","the rotated grid balances on one corner, frozen mid-turn"),
10:("crenellated wall of yellow porous tuff, X-bracing of old railway sleepers with iron straps","volcanic upland with black sand","some openings are sealed by square blocks of still water"),
11:("white concrete cross frame, translated copies in riveted aluminium and board-formed concrete, frosted glass","wet reflective tidal flat","the copies leave fresh drag marks in the sand"),
12:("hierarchy of materials: polished travertine main block, brick secondary parts, concrete block and corrugated sheet minor parts, gilded bronze folded top","terraced olive hillside","the gilded top reflects a sun that is not in the sky"),
13:("grid wall of marble chips and cracked plaster, triangular shards of slate, glass and splintered wood","dry riverbed","the shards already in Image 1 hang frozen mid-explosion with dust suspended"),
14:("grid of hardwood beams with painted metre marks, steel tape bands, fair-faced concrete columns, brass survey studs","survey field with stakes and string lines","every metre mark lines up perfectly with the horizon"),
15:("white rendered grid facade, welded steel box beams and timber gangways lashed with rope","edge of a tall beech forest","the connecting beams sag slightly like ropes under tension"),
16:("two identical grey brick towers, two mirror-image granite boulders between them","still lake shore with reeds","towers and boulders are perfect twins down to every stain"),
17:("rusted steel channel perimeter frame, slender limestone fins and tall columns, galvanised diagonal bar","fenced field on a dry plain","inside the frame the field is snowy, outside it is summer"),
18:("sparse elements: thin steel frames, lichen-covered concrete cubes, glass-block panel, stone slabs","open moorland with junipers","each element casts its soft shadow in a different direction"),
19:("smoked oak frame, perforated rusted plate tower, overturned concrete slabs with soil and roots on their undersides","dark ploughed field","overturned slabs carry clods of grass facing the sky"),
20:("concrete shelving grid, each cell lined with a different material: brick, oak, slate, cork, tile, copper","botanical garden lawn","each cell is lit by its own slightly different daylight"),
21:("nested frames of curved laminated timber and rolled steel bands, polished concrete spiral","birch wood in winter light","the curved timber is still alive, sprouting fresh green shoots"),
22:("crossing grids in courses of rammed earth, slate, oak and limestone, terracotta courses","sedimentary cliff with grassy ledges","its layers continue exactly the rock strata of the cliff behind"),
23:("repeated precast concrete bays, folded black steel elements, identical square windows","flat farmland with a straight row of poplars","poplars and clouds repeat the rhythm of the bays"),
24:("translucent alabaster and frosted glass panels in thin steel frames, floating alabaster fragments","vast empty salt flat","a perfect circle of bare ground directly beneath the structure"),
25:("a grid of separate white plastered cubes floating free with open sky between them, slender charred timber rods, one cube clad in polished brass","dark conifer forest","the brass cube glows softly with its own light"),
26:("white plastered wall with square openings, weathered steel and timber beams touching at single polished points","rocky shore with smooth boulders","beams balance on a single point of contact"),
27:("checkerboard of white limestone and black basalt cubes, recesses alternating with projections","mountain pass with snow and dark rock","each cube is lit from a different side"),
28:("white concrete facade crowded with recessed panels, steel frames, grilles, timber slats and window grids, small grid towers and jagged concrete fragments on top","dense overgrown thicket","the clouds mimic the crowded shapes below"),
29:("two white concrete walls side by side, one with square recesses and its twin with identical projecting cubes, jagged fragments on top, thin rusted diagonal bars","calm reflecting lake","each wall casts the shadow pattern of the other"),
30:("reinforced concrete frame with beams broken mid-span, bent rusty rebar, interrupted brick infill","overgrown disused rail yard","grass grows only inside the gaps of the broken beams"),
}
VW={'P0_disegno':('flat frontal elevation, long telephoto','400mm'),'P0b_frontale_prospettiva':('frontal perspective, level camera','35mm'),
'P1_frontale_basso':('low front-oblique two-point perspective, verticals vertical','24mm shift'),'P2_retro_basso':('low rear two-point perspective, verticals vertical','24mm shift'),
'P3_laterale_basso':('low side two-point perspective, verticals vertical','24mm shift'),'A2_assonometria_closeup':('high oblique close-up, almost flat telephoto','600mm')}
def sp(n,v):
  m,s,z=S[n]; w,l=VW[v]
  return (f"Retexture Image 1 ({w}) into a real photograph. Keep every element, fragment, angle, count and the exact camera and framing identical; add, remove or simplify nothing; white space becomes sky and landscape. "
          f"Materials, real with micro-detail: {m}; moss, rust streaks, stains. Setting: {s}; {z} (no extra objects beyond Image 1). Even homogeneous haze, no fog walls. Ultra-sharp 150MP medium-format photo, {l} lens, overcast, no people, no text.")
