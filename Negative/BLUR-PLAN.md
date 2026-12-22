# How blurred is the typing?

Written 21 December 2026, after the survey and before this measurement.

The survey gives MAJOR a share of 1% to 70% depending on the blur. The matched blur of 7.5 came from letter scores, which also depend on the typeface. This measures blur from the spectrum of the typing, without comparing letters.

1. Cut a window of 39 by 45 pixels around every marked slot of line 2 on All-70B, except slots 24 to 28 and 9 to 15. Taper it and take its power spectrum. Average.
2. Do the same at 400 random places on the blank strip. That is the grain. Subtract it.
3. Do the same for planted random words without grain, for blur sigma from 2 to 14 in steps of 0.5, with letters from page 5 and page 29.
4. Average each spectrum in rings of spatial frequency. Use rings from 0.02 to 0.10 cycles per pixel. Fit sigma with a free overall scale by least squares, each ring weighted by the uncertainty of the memo spectrum, from 1,000 resamplings of slots and grain windows.
5. Report the best sigma for each source page and the middle 95% of the resampled fits.

**Check of the method.** Plant 30 random letters in the real blank strip at sigma 5, 7.5 and 10 with the memo's contrast, 100 times each, and recover sigma the same way. The method is used only if the median recovered value is within 1 of the truth at all three.

The share for MAJOR is then read from the survey at the measured blur. If the interval spans values where the share changes tenfold, the result is that the blur is not known well enough.

## Second version, written after the first failed its check

The first version recovered sigma 5 and 7.5 but gave 11.5 for 10 with page 5 letters, so it is not used. It gave 8.5 and 8.0 for the memo, with intervals from 5.5 to 14. It had 28 letters.

The second version changes one thing: more letters. It uses the marked cells of lines 2 to 8 right of x = 1650, where the paper is flat and in the same focus. Cells and line positions are those of the first study (`shape-inputs.json`), and a cell counts as marked when its stored contrast in copy A is above 18. Slots 9 to 15 and 24 to 28 of line 2 stay out. The check plants the same number of letters as the memo supplies. The rule for using the method is unchanged.
