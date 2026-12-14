import hashlib, sys
lg_nm = int(sys.argv[1])
s = open("sde_dvs.cmd").read()
old = '(define Lg  0.05)          ; gate length 50 nm [P, Sec. III]'
new = f'(define Lg  {lg_nm/1000:.2f})          ; gate length {lg_nm} nm [STUDY 13 Dec 2026: L_G scaling; 50 nm in P, Sec. III]'
assert s.count(old) == 1, "Lg line not found once"
hdr = (f";; L_G study 13 Dec 2026: this deck = the frozen Device 2 deck (md5 2c7b1cbeac46003df1a859685dcaf954) with one change:\n"
       f";; gate length {lg_nm} nm instead of 50 nm. Everything else (stack, access, mesh rules, physics) is unchanged.\n")
s = hdr + s.replace(old, new)
open("sde_dvs.cmd", "w").write(s)
print(f"sde_dvs.cmd for L_G = {lg_nm} nm, md5", hashlib.md5(s.encode()).hexdigest())
