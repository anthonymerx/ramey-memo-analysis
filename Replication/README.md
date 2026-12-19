# The Ramey Memo
## Testing two readings of the second line

Anthony Mercer · 17 December 2026 · Replication supplement

The research note tests whether particular layouts and letter shapes are compatible with two reproductions of one photograph. Both reproductions share the same negative. The photograph supplies no verified text against which to measure recognition accuracy.

### Reproduce the tables

Extract the full archive. In this directory, use Python 3.9 or later with NumPy installed. Run the following command without optimization so that assertions remain active.

```
python study_check.py
```

This verifies the input hashes and the supplied numerical tables, refits the line from aligned samples, recomputes letter comparisons, and checks each candidate against its saved distribution. It requires no network connection. Differences in floating-point libraries may affect final decimals. To recreate the distributions from the original English list, obtain [the list](https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt) and run the command below with its path.

```
python study_check.py google-10000-english.txt
```

For a complete rerun from the two published JPEGs, follow [the image pipeline](original/README.md). Registration, sampled bands, character templates and normalized scores were regenerated for this edition. All aligned samples and stored two-decimal letter scores matched in this environment. Reproduction on other systems may depend on installed fonts, image decoding and arithmetic.

### Figure 2 · Word spacing

- The image band in `row-inputs.npz` covers columns 760–2975 and rows 220–469 in copy A. Copy B was registered to A. The line trace uses local darkness with a smoothness penalty. The frequency search for pitch spans 25 to just under 55 pixels in steps of 0.025. The first analyzed position is the cell nearest x = 930. A two-cluster split minimizes within-group squared error across the line. The estimated pitch describes these registered images.
- `spacing-settings.csv` crosses three smoothness multipliers (0.5, 1, 2), three widths and heights (19, 25, 31 pixels each) and three offsets to the background bands (26, 29, 32 pixels). X denotes a mark and a hyphen denotes a gap. This produces 81 sensitivity settings per copy. They reuse the same evidence. The pitch, phase and threshold are refitted. The word proposals are absent from that fit.
- `default-contrast.csv` supplies Figure 2. The default uses 1, 25, 25 and 29 respectively. Each bar shows local contrast divided by its copy’s threshold, clipped at zero for display only. Positions in this figure start at 1. The grid models a fixed character pitch and one blank between words. A narrow letter can fall below threshold. A mark can be punctuation or noise.
- `position-counts.csv` shows all 52 positions. The local result covers 23–33. Rudiak and the constructed STORY control predict the observed gap pattern throughout this interval. Kirby predicts ink at 29 and 33 and a gap at 32. This comparison is conditional on the proposed alignment and the word boundaries. The fit is weaker elsewhere. Position 10 was classified as a mark in 35 of 81 settings in A and 81 of 81 in B.

### Figure 3 · Letter comparison

- A separate earlier grid follows hand-traced lines. The seven characters begin at zero-based index 13 on its line 2. Coordinates and 26-letter scores are in `shape-inputs.json`. The letter score grid and spacing grid have different origins.
- Six modern typefaces, two weights and three paired choices of glyph dimensions and blur give 36 settings. For each candidate letter the model maximizes normalized cross-correlation minus 0.0018 times squared displacement. Horizontal and vertical shifts range from −4 to +4 pixels in steps of two. Each score is centered across A–Z at the position and then by the mean residual for that letter over selected dark cells. Values are scaled by 1,000. The script averages over positions and both copies, giving each equal weight.
- `letter-templates.npz` stores two candidate words by setting, image and position. `font-sensitivity.csv` reports VICTIMS minus REMAINS. A family average includes six settings. `letter-omissions.csv` gives all single omissions, separately by reproduction and pooled. The omission check keeps the grid fixed. There is no independent reason to discard the third position. The settings are related and their counts are descriptive.
- `unrestricted.csv` compares the best A–Z choice at each position to five unverified proposals. Eight of 29 letters and no complete words agreed. This measures agreement with the proposals. It cannot establish the true accuracy of either the proposals or the model.

### Table 1 · Comparison list

`word-comparisons.csv` gives all 27 comparisons, including the eight selected for display. `reference-scores.npz` contains the comparison distributions. The 10,000 unique entries include proper names and abbreviations. The location and length were supplied in advance. Each entry of matching length is scored once, excluding the candidate itself if present. The numerator counts ties and higher scores. The list is modern and gives every entry equal weight. The proportions are neither p-values nor posterior probabilities.

The controls use letter scores rounded to two decimals before aggregation, allowing exact integer comparisons. Figure 3 uses individual unrounded template scores. Differences are negligible at the displayed precision. The word-list digest is checked in `wording_checks.py`. Additional functions in the original pipeline document exploratory trials and do not constitute a transcription.

### Sources

1. J. B. Johnson. Fort Worth Star-Telegram Photograph Collection, Special Collections, University of Texas at Arlington Libraries, 8 July 1947. [Copy A via Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Gen_Ramey_Roswell_memo_1947.jpg). Detail reproduced in Figure 1 and cropped for Figure 2.
2. K. D. Randle (2022). [A Grounded Theory Update on the Roswell UFO Incident](https://doi.org/10.31275/20222635). Journal of Scientific Exploration 36(2), 264–288. Copy B from figure 10, p. 284. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Registered and sampled for noncommercial research.
3. J. Houran and K. D. Randle (2002). [“A Message in a Bottle”](https://www.researchgate.net/publication/228706129_A_Message_in_a_Bottle_Confounds_in_Deciphering_the_Ramey_Memo_from_the_Roswell_UFO_Case). Journal of Scientific Exploration 16(1), 45–66. Table 1, entries RII and K, p. 56.
4. J. Kaufman. [Google 10,000 English](https://github.com/first20hours/google-10000-english). The original list is available separately.

Original text and analysis © 2026 Anthony Mercer. Source photographs, publications and other third-party materials retain their own attributions and terms.
