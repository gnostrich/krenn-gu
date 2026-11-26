# Adversarial review (Sonnet) of Krenn-Gu EqSystemN 8 6 SAT proof

Verdict: no soundness hole found in the encoder. Items below.

1. Clause soundness: OK.
 - krenn_hier.py expansion (l.~60-80): z=1 -> OR terms; z=0 -> not exactly one term; t = x AND z(sub). Valid over a domain; z shared by (verts,colours) key, correct. Size-2 subsets use x directly, size 0 -> True.
 - fibre.py: one[] has full equivalence (counter checked clause by clause). g lower bound, colv/ok/sup/const upper bounds. sup[M',M] ranges over ALL 104 other matchings, any cell of a multi-cell edge counts (fibre.py:81-88). Edges shared with M skipped (supported by M). cv(u,w,p) with u>w goes through enc.x transposition (krenn_sat.py:56-59), correct. No over-strong clause found. g[M] -> const or other support is exactly NOUNIQ at iota_M.
 - Empirical: I fed the real (6,2) and (4,2) corpus witness supports (x fixed by assumptions) into Hier + all-colourings add_top + fibre: SAT both (nice, <1 min). So no over-strengthening on those.
 - Static certs (cert_case.build) use only static clauses (base_case + fibre + slice tops); CEGAR not part of UNSAT claim. add_top of arbitrary colourings always sound.
2. Exception map / injectivity: OK. Lean FullColumnAt (ref/n6d4.lean:1970): exists rootColor with orderedWeight root nbr rootColor output != 0, and for all rootColor, other != output: weight = 0. krenn_sat.full_at (l.64-71) uses x(r,u,a,c) (root side first, a=root colour, c=nbr colour; transposed when r>u): exact match. Two colours c!=c' sharing nbr u: column c' zero vs nonzero, contradiction -> injective. D=6, 7 nbrs -> unique unselected e(r) != r, fixed-point-free. Hypotheses (n=6>=2, D>=3) hold. sel exactly-one both ways is consistent (bijection).
3. emaps 291: OK. Independent Burnside (conjugacy orbits of fixed-point-free maps): n=2..8 -> 1,2,6,13,40,100,291. Independent AHU-style canonicaliser on emaps.digraphs(n) realisations: 40/100/291 pairwise distinct for n=6,7,8, all fpf. (Note: 291 is A001373-style count; not just recalled.)
4. Joint WLOG (C3+C4): OK. Sequential: first relabel vertices so e is the chosen canonical rep (anchor choice transported), then permute colours so a_0 sorted; colour perm does not change e or vertex labels. Not conflicting; the only residual freedom (centraliser of e) is simply unused.
5. Orientation: OK. x() transposes (u,v,a,b)->(v,u,b,a) when u>v; used consistently in full_at, fibre, hier. Corpus pmSumN uses W(v,u,iota v,iota u) with v<u, matching.
6. Minor / UNSURE (not holes): (a) the Lean FULL lemma itself and relabelWeights_eqSystem not re-checked by me beyond statement; (b) unverified Python encoder -> CNF is the trust boundary (as results.md says); (c) at time of review 291/291 have a result, 66 drat-trim VERIFIED, 231 solve-only UNSAT (uncertified); (d) drat-trim -t 50000 fine.

Literature (quick): no source found settling N=8,D=6.
 - https://leanprover-community.github.io/archive/stream/524981-Formal-conjectures/topic/Existence.20of.20monochromatic.20quantum.20graphs.html (Krenn: no solution known/provable for N>=6,d>=3)
 - https://raw.githubusercontent.com/google-deepmind/alphaproof-nexus-results/main/APNOutputs/AICollaborator/QuantumOptics/MonochromaticQuantumGraph.lean
 - https://drops.dagstuhl.de/storage/00lipics/lipics-vol306-mfcs2024/LIPIcs.MFCS.2024.41/LIPIcs.MFCS.2024.41.pdf (sparse graphs)
 - KitaKen1 GitHub repo page (first 151 repos listed) showed no matching repo in first page; n10-d8 / n6-d4 READMEs are in attack/ref.
