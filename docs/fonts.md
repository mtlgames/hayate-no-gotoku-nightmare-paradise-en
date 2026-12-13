# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/MPLUSRounded1c-Bold.ttf | https://github.com/google/fonts/tree/main/ofl/mplusrounded1c, v1.060 | OFL 1.1 (fonts/OFL-MPLUSRounded1c.txt) | yes, as rendered glyphs | English glyphs in the game font, outlined styles 0005-0007, 0009, 0010 (tools/engfont.py, 15 px) | subset to Latin (pyftsubset U+0020-007E, 00A0-00FF, 2010-203A, 2190-2193, 2665, 266A) |
| fonts/MPLUSRounded1c-Medium.ttf | same, v1.060 | OFL 1.1 | yes, as rendered glyphs | English glyphs, thin white styles 0008, 0011 | same subset |
| fonts/LilitaOne-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/lilitaone (main, 2026-12-13) | OFL 1.1 (fonts/OFL-LilitaOne.txt; Reserved Font Name "Lilita") | yes, as rendered pixels in textures | English title logo (tools/logo.py: title, intro pieces, menu/loading backgrounds, save icons, ICON0) | none |
