# What fits the five marks?

Anthony Mercer · 20 December 2026 · Exploratory follow-up, revised after audit on 21 December

[Three-page note](Ramey-follow-up.pdf) · [Reader questions, responses and next experiments](FEEDBACK.md) · [First study](../Mercer-Ramey-Memo.pdf)

A [reader’s proposed line 2](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udx5frr2ld1/) offered a useful challenge to the original comparison. **MAJOR** and **WRECK** occupy the same five positions. On the original scores, MAJOR beat all 1,381 other five-letter entries in the comparison list. It also beat WRECK after dropping each letter in turn. The letter matcher has no way to decide whether those five marks form a word, whether the right word is in the list, or whether the rest of the sentence makes sense.

**Audit correction.** The first version of this follow-up excluded column centers in a strip while computing the pitch and threshold. Some smoothing windows still touched the strip. The corrected horizontal fit excludes entire overlapping windows and generates its own grid. This changes the spacing count for A from 44 to 43 of 45 and the uncentered Dallas rank of FINDING from fifth to fourth. The December 17 study used a different fit. Its files and findings are unchanged.

**Label correction, 21 December.** A second reading of all 541 letter samples, shuffled and without their labels, found one real error. The operator of the 7 July telegram typed CONCIEVABLY. The label file had corrected the spelling, which put an I in the E template and an E in the I template. Fixing it moves MAJOR from first to second on the centered page 29 scores. [All readings](label-review.csv) are recorded.

**What held up.** MAJOR stayed ahead of WRECK with letters from two more 1947 pages. The case for identifying the word is weaker. In a wider dictionary, a name edged out MAJOR on centered scores with every 1947 reference page. At high simulated blur, neighboring letters can also make a known C look like M. [The audit data](#new-reference-page-and-larger-dictionary) and [the hidden-strip test](#what-survives-a-change-in-geometry) show where the result changes.

**Tested on the negative, 21 December.** The ranks below hold on [a scan of the negative](../Negative/README.md). Known words planted in the memo's own grain show how far to trust them. MAJOR is a serious candidate and is not established. Its chance is 5 to 75%, depending on the source of letters and the blur, if every listed word was equally likely.

## Reading the results

The counts below measure how many other entries at the specified location scored higher. Smaller counts mean a better rank. No ties with these candidates occurred. The 1947 columns use the same comparison list with Z entries removed because the reference sample lacks Z. WRECK is missing from the list, so it faces one more competitor than MAJOR. The rows describe selected hypotheses, with lengths and positions supplied in advance.

| Line 2 slots | Word | Original scores | Period letters | Period letters after centering |
| --- | --- | ---: | ---: | ---: |
| 9-15 | VICTIMS | 117 / 1,465 | 108 / 1,449 | 31 / 1,449 |
| 9-15 | REMAINS | 67 / 1,465 | 8 / 1,449 | 16 / 1,449 |
| 9-15 | FINDING | 1 / 1,465 | 3 / 1,449 | 0 / 1,449 |
| 24-28 | WRECK | 416 / 1,382 | 478 / 1,368 | 764 / 1,368 |
| 24-28 | MAJOR | 0 / 1,381 | 0 / 1,367 | 0 / 1,367 |
| 30-32 | YOU | 114 / 671 | 104 / 662 | 171 / 662 |
| 30-32 | WHO | 20 / 671 | 4 / 662 | 64 / 662 |

- [Competition on the original scores](competition.csv) and [the full comparison](list.csv) include additional controls. TIMOTHY ranked first at slots 9-15 with the original and uncentered period scores. FINDING was already in the [earlier exploratory tests](../Replication/original/checks.py). The reader reported a model-generated suggestion and may have encountered previous interpretations. This is a post hoc comparison.
- [Omitting one position at a time](word-omissions.csv) leaves MAJOR ahead of WRECK in all three pooled comparisons. Removing the first letter puts REMAINS ahead of FINDING under both period methods. The letter scores and margins have different baselines across models. Compare signs and ranks within each method.
- [Per-setting results](period.csv) show that MAJOR outranks WRECK in 96 of 96 comparisons. In the seven-letter slot, uncentered scores prefer REMAINS over VICTIMS in 48 of 48 and centered scores in 36 of 48. The third letter always favors M over C. None of the 96 unconstrained seven-letter outputs equals FINDING, REMAINS or VICTIMS.
- [Other suggested words](alternatives.csv) include WHICH versus WOULD after the proposed BALLOONS, and two orderings of the proposed signature. These use the original scores and assumed locations. No full transcript is warranted.

### What survives a change in geometry?

The local pattern in slots 23-33 is `-XXXXX-XXX-` in **43 of 45 settings in A and 44 of 45 in B**. On the outside grid at 1.25 times the cutoff, shifting eight pixels right loses position 25 in both copies. Shifting eight pixels left loses position 26 in A. Each copy keeps the gap at 29 even there. An aligned MATERIAL would require ink there. All seven earlier positions register as marks in only 7 of 45 settings in A and 29 of 45 in B. A faint letter can look blank. Both reproductions share one exposure.

[Coordinates](geometry.csv) are in copy A pixels. [Spacing](spacing.csv) uses the published automatic trace with default contrast parameters. All three grids cross five horizontal shifts (-8, -4, 0, 4, 8 pixels) with three threshold multipliers (0.75, 1, 1.25). The reported ratios use the unscaled cutoff. These settings describe sensitivity and carry no sampling probabilities.

| Grid | Computation |
| --- | --- |
| global | Reuse the original line-wide frequency search and phase. |
| local | Let phase vary smoothly around the global pitch using a Gaussian window with standard deviation six pitches. Reject any non-increasing sequence of centers. |
| outside | Exclude x = 1660 through 2290 inclusive. Drop any 101-pixel smoothing or 25-pixel contrast window crossing those columns when fitting pitch, phase or cutoff. Generate centers from the outside pitch and phase alone. The vertical trace still uses the whole band. This only checks the horizontal fit and threshold. |
| hand | For shape comparisons only, map old cells 5-53 to slots 1-49 and interpolate the original hand trace. Use global mark flags for the baseline. |

In development, the original optional split-grid routine mapped two slots in B to the same center. That violates the one-slot-per-character premise. The local fit above avoids that rounding step. The published 81-setting analysis used the global grid.

**If even the vertical trace is hidden, the line can be missed.** In a separate [holdout test](hidden.csv), replace every pixel in the indicated strip with the mean luminance outside it. Fit the vertical trace, pitch, phase and cutoff before restoring the original pixels to measure contrast. Compare the traced path across the uniform strip with a straight line connecting the same visible endpoints. Both variants use the same horizontal fit. The narrow interval covers the tested cells. The wider interval also removes nearby cues. This tests predicting a curved row from its surroundings, a harder task than following visible text.

| Hidden x range | Path across the strip | Copy A, exact matches | Copy B, exact matches |
| --- | --- | ---: | ---: |
| 1750-2200 | Automatic trace | 0 / 15 | 13 / 15 |
| 1750-2200 | Straight line | 4 / 15 | 6 / 15 |
| 1660-2290 | Automatic trace | 0 / 15 | 8 / 15 |
| 1660-2290 | Straight line | 0 / 15 | 0 / 15 |

These counts use the same five shifts and three cutoff multipliers as above. With the wide mask the automatic trace in A moved by up to 25 pixels at the tested slots. All eleven positions fell below cutoff at the default settings. That is a failure to locate the row. It cannot be used to infer eleven spaces. The hidden fits are reported separately and never enter the word rankings.

### New reference page and larger dictionary

A third [telegram dated 7 July 1947, mirror p. 29](https://documents2.theblackvault.com/documents-5/ufos/fbi/ufo2.pdf#page=29) supplies [163 more letters](labels29.csv) across 25 groups in [samples29.npz](samples29.npz). The Dallas J and the New Orleans J both come from OBJECT. The new J comes from JULY. Page 29 also contributes two examples of K to compare with the single Dallas K. None of these pages identifies Ramey’s equipment. Page 29 is set in a sans-serif face. The Dallas and New Orleans pages have serifs.

A fourth page adds [87 letters](labels52.csv) in [samples52.npz](samples52.npz). It is a [second New Orleans teletype, 8 July 1947, mirror p. 52](https://documents2.theblackvault.com/documents-5/ufos/fbi/ufo2.pdf#page=52). It contributes two examples of K, three of M, four of C and one V. It has no H, J, Q, X or Z. In that comparison H, J and X stay with Dallas. We left out ten letters crossed by pen strokes.

[Reference substitutions](reference-pairs.csv) compare the main Dallas templates with five changes. Four use page 29 and replace only J, only K, both, or the full shared alphabet. The fifth uses the 21 letters available on page 52. Dallas and page 29 share 24 letters. We excluded Q and Z from the dictionary audit across all methods. Q remains in the Dallas alphabet for the original comparison. Its unused coordinate in the substitution tests cannot affect any of the candidate scores. On both copies MAJOR beat WRECK in every setting of every reference substitution. All those comparisons reuse the same image data.

In this audit each pool includes the proposed words, including WRECK. [Matched pools using the first list](common-ranks.csv) contain 1,355 five-letter entries. [Wider pools](wide-ranks.csv) use the American English dictionary from Debian. Keep ASCII letters only, uppercase, remove duplicates, match the length and restrict to the common alphabet. These rules retain some names and abbreviations. Neither list represents message frequencies in 1947.

| Templates | Scores | MAJOR pooled rank, 1,355 entries | MAJOR pooled rank, 5,811 entries | Sole firsts among 5,811 before pooling |
| --- | --- | ---: | ---: | ---: |
| Dallas | Raw | 1 | 1 | 48 / 48 |
| Dallas | Centered | 1 | 2 | 16 / 48 |
| Page 29 | Raw | 1 | 1 | 30 / 48 |
| Page 29 | Centered | 1 | 2 | 8 / 48 |
| Page 52 | Raw | 1 | 1 | 35 / 48 |
| Page 52 | Centered | 1 | 2 | 13 / 48 |

The original modern score also places MAJOR first among 5,811. With centered scores LAJOS leads MAJOR by 2.7887 points on the model’s scaled mean with Dallas templates and by 3.6486 with page 52. KLIMT leads by 1.6712 with page 29. FINDING ranks 41st on raw Dallas scores and fourth after centering in the 11,320-entry pool. The identity of a top-ranked entry is sensitive to plausible changes to the test. The exercise explores alternatives after seeing earlier results. It does not constitute blind validation.

For each scoring method, rank the average letter scores across settings and separately rank every setting before pooling. The latter ranks can vary widely. `margin` gives the candidate’s mean letter score minus that of its best rival. A tie for first place is never a sole first. Only pooled data are available here for the original modern A-Z scores, hence one row of input to that rank calculation.

### How distinctive is the original reversal?

With the original rounded scores at slots 9-15, exactly one single-letter omission reverses the ordering for 246,189 of 1,073,845 unordered seven-letter pairs. Dropping position three reverses 143,952 pairs. Only 630 of those reversals match or exceed **both** absolute VICTIMS/REMAINS margins, before and after omission. These comparisons reuse letters, words and pixels. Their counts depend on the selected word list and the margins chosen after seeing the results. They are descriptive, with no significance or confidence interpretation.

[Reversal counts](reversals.csv) compare the two pooled integer sums, using strict changes of sign. Ties contribute to the denominator and never count as reversals. The column `both_margins` always uses the original position-three reversal as its reference. This test does not require unanimity across template settings.

## Period letters and known text

[David Rudiak](https://www.roswellproof.com/Methods.html) previously used the Dallas FBI message among his period examples. The main comparison samples two separately dated teletypes from [FBI UFO files, part 2, PDF pages 5 and 6, The Black Vault mirror](https://documents2.theblackvault.com/documents-5/ufos/fbi/ufo2.pdf#page=5). The [FBI Vault](https://vault.fbi.gov/Roswell%20UFO/Roswell%20UFO%20Part%2001%20%28Final%29/view) also catalogs the Dallas document. Pagination, compression and annotations can vary across copies. These two documents do not identify the machine used for the photographed page. No Model 15 or 19 identification is assumed.

| Source in the specified PDF | Role | Manually selected samples |
| --- | --- | ---: |
| p. 6, FBI Dallas, 8 July 1947 | Template source | 201 letters in 25 groups |
| p. 5, FBI New Orleans, 7 July 1947 | Test source | 177 letters in 25 groups |

[Labels](labels.csv) give zero-based pixel centers from the top left. Each record corresponds to a 23 by 19 binary ink array in [samples.npz](samples.npz). Labels were assigned from readable words with context, including some broken characters. The two pages differ in ink quality and share a digitized collection. Selection, labeling and analysis were AI-assisted and unblinded. Only Dallas templates are used to score either page of known text. The substitutions from pages 29 and 52 apply solely to the photograph.

**Second reading.** On 21 December every sample on pages 5, 6 and 29 was read again from shuffled tiles with no label, position or neighbor shown. The reader was an AI model, as in the first round, so this is a blind check and not an independent human one. It agreed on 534 of 541. One swapped pair was a real error and is corrected. The other five disagreements are broken or underlined letters, four on page 5 and one on page 6. Those keep their labels from context. [label-review.csv](label-review.csv) lists each sample with both readings. A human reader who has not seen the words is still needed. So are more examples of J. Four pages supply three.

**Matching.** Average the Dallas ink arrays by letter. Project each average onto a 15 by 13 grid with three-pixel spacing using Gaussian weights. A nominal 16 by 23 source glyph maps to widths, heights and blur sigma of (25, 27, 6), (28, 29, 7.5) and (24, 25, 5) pixels. For each template, maximize zero-mean normalized correlation across 25 shifts on a two-pixel grid from -4 to +4 per axis, subtracting 0.0018 times squared displacement. There is no language model, lookup of adjacent words or internet call in this step.

**Photo.** Sample darkness along the trace at horizontal shears of 0 and 0.10 pixels per vertical pixel. Cross two copies, four grids, two shears and three templates per letter. Compare the 48 settings raw and again after subtracting each letter’s mean score on the grid’s default marked cells outside slots 9-15 and 23-33. Scale by 1,000. Each setting gets equal weight in its pool. The two period methods share measurements. This changes the sampling and centering as well as the lettering relative to the original study. A difference cannot be attributed solely to the choice of font.

**Controls.** The New Orleans samples use a fixed 27 by 28 projection and Gaussian blur sigma 5, 7.5 or 10. Normalize each projected letter to a peak of one. Test with and without independent integer shifts up to four pixels per axis and Gaussian noise with standard deviation 0.10. The seeded perturbations repeat across blur settings. Average raw scores over the three reference settings. Noise, blur and isolated characters are synthetic. These tests omit neighbor bleed, folds, lens distortion, film grain and the need to find word boundaries. They do not calibrate the photographed memo.

| Blur | Added shifts and noise | Correct letters | Exactly right without a list | First among listed words |
| ---: | --- | ---: | ---: | ---: |
| 5 | No | 117 / 177 | 1 / 25 | 20 / 21 |
| 5 | Yes | 116 / 177 | 1 / 25 | 20 / 21 |
| 7.5 | No | 110 / 177 | 0 / 25 | 19 / 21 |
| 7.5 | Yes | 97 / 177 | 1 / 25 | 16 / 21 |
| 10 | No | 31 / 177 | 0 / 25 | 11 / 21 |
| 10 | Yes | 41 / 177 | 0 / 25 | 9 / 21 |

[Predictions](predictions.csv) and [totals](controls.csv) include all examples. Restricted to C and M, all 14 C and five M examples were classified correctly under every condition. The open alphabet has 25 choices. [Word rankings](known-words.csv) require the exact answer to be present and to lead uniquely. Four words are absent. There are only two five-letter examples and just one is listed.

**Another page and the effect of neighboring letters.** We also tested the 163 letters on page 29 against Dallas. At sigma 7.5 without shifts or extra noise, [70 of 163 letters and zero of 25 whole words](control29.csv) were right without a list. [Sixteen of the 21 listed words](known-words29.csv) led their lists. [Individual predictions](predictions29.csv) use the same settings as page 5. Each page is a convenience sample from the same digitized file. Reusing page 29 for the separate template comparison cannot establish which template is best for the photograph.

A [separate simulation](neighbors.csv) adds the Gaussian contribution of each immediate neighbor in the same group at a pitch of 38.8 pixels. Keep the central glyph’s original peak normalization, shifts and noise. There is no contribution across a word boundary. At sigma 10 without extra noise or shifts, the C/M comparison gets 9 of 14 Cs correct on page 5 and only 1 of 12 on page 29, down from 14 and 12 in isolation. All five and two Ms respectively still win. The test therefore shows a possible source of error in the direction of M under heavy blur. The true blur in the memo is unknown. This simulation does not identify the third letter.

**Constructed controls.** [Five-letter comparisons](five-letter.csv) use all 1,322 list entries the test page can supply, plus WRECK. This pool differs from the photo pool because both pages must represent each letter. At sigma 7.5 without added shifts or noise, MAJOR ranked first in 7,150 of 7,800 combinations of available test glyphs and WRECK in 28,829 of 42,336. In a direct two-way test both won all their own combinations at that setting. Every MAJOR reuses the same J, and both pages have just one J. The `neither` rows use one seeded draw for each other entry and include STORY, also shown separately. The combinations are dependent. They say nothing about the relative frequency of words in real messages.

[Seven-letter comparisons](recombined.csv) resample the same damaged letter scores with replacement 1,000 times per source word per condition, forcing a choice between VICTIMS and REMAINS. For FINDING at blur 5 without extra shifts or noise, 689 trials reverse the ordering after dropping letter three. Both choices are wrong by construction. Reusing samples in this way tests a possible failure mode. It does not reproduce the original paper’s 36-setting unanimity test.

## Reproduction

Run from the repository root with Python 3.9 or later and NumPy. The verified environment used Python 3.12 and NumPy 2.4.4. No browser or AI service is required.

```sh
python3 Replication/study_check.py
python3 Followup/run.py
python3 Followup/test_followup.py
```

The second command verifies both manifests and recomputes 14 tables offline. The third tests the geometry, isolation of masked pixels, template substitutions, letter order, word boundaries, candidate pools and ties. To reproduce all 21 tables, use the two external word lists. Each list is optional and the runner checks both digests.

- `--words` uses the [original 10,000-entry list](https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt) for six tables, including the matched-pool audit.
- `--wide` uses [Debian wamerican 2020.12.07-2](https://packages.debian.org/bookworm/wamerican) for `wide-ranks.csv`. The SCOWL project is credited in the package’s copyright file. To extract the list without installing anything on Debian or Ubuntu, run the commands below in a fresh directory containing the study folders.

```sh
curl -fL https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt -o words.txt
curl -fL https://deb.debian.org/debian/pool/main/s/scowl/wamerican_2020.12.07-2_all.deb -o wamerican.deb
echo "c8f8e2b2ad0d37bfdd41f0e40f1e4c8e5f907467d768a1d3698b164e9617f0b4  wamerican.deb" | sha256sum -c -
dpkg-deb -x wamerican.deb dictionary
python3 Followup/run.py --words words.txt --wide dictionary/usr/share/dict/american-english
```

The default compares bytes. To inspect numerical differences, append `--output /tmp/ramey-tables` to generate fresh files in a separate directory. Platform differences may affect last decimals. Period list comparisons round the pooled scaled letter values to four decimals. Known-text comparisons round unscaled scores to seven decimals. Original comparisons use integer hundredths as in the first study. The original hand grid uses zero-based cells in `alternatives.csv`, `competition.csv`, `list.csv` and `word-omissions.csv`. For line 2, subtract four from the cell to get the one-based slot in the note.

To check all 628 samples against the linked mirror, save that PDF as `ufo2.pdf` and use Poppler. The PDF SHA-256 is `207411aa1f46d092ac264eed05c94212889ea055d70f43a9238ac75763330356`. The four raw raster digests are checked before extraction.

```sh
mkdir -p rasters
pdfimages -f 5 -l 6 ufo2.pdf rasters/raw
pdfimages -f 29 -l 29 ufo2.pdf rasters/extra
pdfimages -f 52 -l 52 ufo2.pdf rasters/p52
python3 Followup/period.py rasters --extra
```

The PDF uses [this HTML source](report.html) printed on US Letter paper at 100% with background graphics enabled and browser headers disabled. The original images, prior readings, word list and third-party terms are credited in the [replication notes](../Replication/README.md#sources). The original PDF, ZIP, numerical data and scripts remain unchanged.
