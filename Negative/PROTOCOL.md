# Does the word spacing survive in a scan of the negative?

Written 21 December 2026, after reading the file headers and before opening any image.

## Question

In copies A and B of the memo, positions 23 to 33 of the second line read gap, five marks, gap, three marks, gap (`-XXXXX-XXX-`) in all 81 spacing settings. Copy A went through a darkroom print. The 2015 scans were made from the negative. Is the pattern there too?

The scans show the same exposure as A and B. A match would say that the pattern does not come from printing or from the first scanner. It would say nothing about which words were typed.

## Files

23 TIFFs from the University of Texas at Arlington, one channel, 8 bits. The main file is `All-70B`. SOURCES.md named the 70B files as the neutral choice before we had them. `All` covers the whole page in one frame. `L-70B` and `R-70B` count as secondary, and only where they cover columns 760 to 2975 of copy A. The other settings of `All` are a sensitivity check on tone. All of them together are one observation.

## Method

1. **Registration.** Find rotation, reflection and scale by correlation with copy A at low resolution. Then refine with the grid of patches, the filters, the quadratic map and the rejection rule in `Replication/original/register.py`. Patch search ranges are in pixels of copy A.
2. **Strict registration.** Repeat without any patch that touches x 1750 to 2200, y 270 to 470 in copy A. The disputed interval then plays no part in the alignment.
3. **Sampling.** Average the scan over a square the size of one pixel of copy A. Sample the band used before, columns 760 to 2975 and rows 220 to 469.
4. **Spacing.** Run the 81 settings of `study_check.py` with the functions in `geometry.py`, unchanged. The line, pitch, phase and cutoff are fitted afresh. The first position is the one nearest x = 930.
5. **Hidden strip.** Run `hidden_fits` from `Followup/measure.py`, unchanged.

## Reading the result

- **Survives:** the full pattern in at least 73 of 81 settings (90%) for All-70B, under both registrations.
- **Does not survive:** fewer than 41 of 81 under either.
- **Unclear:** anything else.
- **No result:** fewer than 25 accepted patches, or a median residual above 4 pixels of copy A.

Whatever comes out is reported, with the count for position 29 alone and for every file. The hidden-strip test failed on copies A and B in most settings, so a failure here is expected and is reported next to theirs. Any later change of method is listed as such.
