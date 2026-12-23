# Amendment 3 to he5: a sensitivity check for tied boards (dated 2026-12-21)

Written on 2026-12-21, **after** the exploratory arm R results (RESULTS-he5-retro.md) and **before**
any arm P data exist. Arm P's snapshot cannot be taken before 2027-07-15. This amendment adds one
sensitivity check. It changes no primary rule, gate, threshold, test or reading in
PREREGISTRATION-he5.md.

## Why

The crowding index G = W / N cannot be computed when the public top 100 are tied (W = 0,
`zero_width`) or when the mid-table noise band is flat (N = 0, `zero_noise`). The pre-registration
left those boards out. In arm R, tied boards were 15% of 2025-26 competitions against 6% of 2020-22,
and they had low top-100 rank agreement (median 0.16 in 2025-26). A tied top is the extreme of
crowding, so leaving it out may bias K2 and K4 toward no effect. We saw this in arm R, which is why
the check is named here, in advance of arm P, and not used to re-grade arm R.

## The added check (arm P, and re-run on arm R only for side-by-side display)

S-ties: on the he1-included competitions with rho100,
- `zero_width` with N > 0: set G = 0.05 (the lower clip), g = ln 0.05;
- `zero_noise` with W > 0: set G = 20 (the upper clip), g = ln 20;
- both W = 0 and N = 0, and `few_top`: still excluded.

Then re-run K2 and K4 exactly as pre-registered (same seeds, permutation and bootstrap counts) on
this enlarged set, and report them beside the primary K2 and K4. S-ties is **reported, never the
basis of a claim**. If S-ties and the primary rule disagree, the primary rule's reading stands, and
the disagreement is reported in the first paragraph of the arm P results.

## Code

The check will be added to `he5_crowding.py` as a separate function with unit tests, in a commit made
before 2027-07-15. That commit must leave every primary output unchanged: its run on the arm R data
must reproduce `results/he5_results.json` field for field, apart from the new S-ties block. If it
does not, the arm P run uses commit c3a94c6 for the primary analysis and reports S-ties from the
new code separately.

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com). Text CC BY 4.0.
