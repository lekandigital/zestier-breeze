import re, sys
p = 'index.html'; s = open(p).read()
ins, ri = sys.argv[1], sys.argv[2]
pat = r"(rimO: \[0, \.73, \.59, \.88\], uo: \[\.71, \.71, \.33, \.71\], wo: \[1\.22, 1\.22, \.3, 1\.22\], inset: \[3\.8, 5\.02, )[^,]+(, 5\.63\], rimI: \[\.23, \.57, )[^,]*(, \.15\])"
s2, n = re.subn(pat, lambda m: m.group(1) + ins + m.group(2) + ri + m.group(3), s)
assert n == 1, n
open(p, 'w').write(s2)
