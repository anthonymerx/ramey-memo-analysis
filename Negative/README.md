# The memo in a scan of the negative

21 December 2026 · Follow-up to [the spacing test](../Replication/README.md)

The first study measured two copies of the Ramey photograph. One of them had been through a darkroom print. In April 2015 the University of Texas at Arlington allowed new scans of the negative itself. We ran the same test on those.

**The spacing survives.** The gap, five marks, gap, three marks, gap at positions 23 to 33 appear in all 81 settings. They also appear in all 81 when the disputed area is left out of the alignment. All nine full-page scans give the same count.

**The letter ranks survive too.** With the 1947 letters, MAJOR ranks first of 1,355 five-letter candidates in both scoring methods. WRECK ranks 548th and 851st.

**Known words planted in the memo's own grain** show how far to trust those ranks. The matcher put the right five-letter word first in 9 to 12% of trials at one estimate of the blur and in 30 to 37% at the other.

**MAJOR is a serious candidate and is not established.** If the marks are one listed word in letters like the FBI's, and every word was equally likely beforehand, its chance is 39% or 75% at the blur measured from the typing itself. At the blur suggested by the letter scores it is 5 or 9%. The two figures are for two sources of letters.

**WRECK fits badly.** When WRECK was planted, it ranked as low as it does on the memo in under 5% of trials at the softer blur and in under 1% at the sharper one.

The first two results remove one doubt: neither comes from the print or from the scanner used for it. The rest sets the limit. The two estimates of blur disagree, and the memo's letters match the FBI samples less well than planted FBI letters do. So the type on the memo is probably somewhat different, and the percentages could be too high.

![The same marks and gaps in copy A, copy B and the scan of the negative.](three-copies.png)

## Spacing

The [protocol](PROTOCOL.md) was written after reading the file headers and before opening an image. The file was chosen earlier, in the [archive note](../Followup/SOURCES.md).

| File | Patches used | Median error, pixels of copy A | Full pattern, 81 settings | Full pattern, disputed area left out |
| --- | ---: | ---: | ---: | ---: |
| All-70B, main | 90 of 90 | 0.24 | 81 | 81 |
| All-55B to All-95B, eight others | 90 of 90 | 0.13 to 0.31 | 81 each | 81 each |
| L-70B, R-70B | 42, 60 | 0.06, 0.11 | no result | no result |

The left and right scans each cover only part of the line, so the protocol gives them no result. The nine full-page files are renderings of one scan at different brightness. They count as one observation. [Summary](summary.csv) · [All settings](settings.csv)

**What still fails.** Hiding the strip while tracing the line breaks the result, as it did before. Numbers are settings out of 15 that recover the pattern.

| Hidden columns | Line across the strip | Copy A | Copy B | All-70B |
| --- | --- | ---: | ---: | ---: |
| 1750 to 2200 | traced | 0 | 13 | 0 |
| 1750 to 2200 | straight | 4 | 6 | 8 |
| 1660 to 2290 | traced | 0 | 8 | 0 |
| 1660 to 2290 | straight | 0 | 0 | 0 |

The spacing therefore depends on seeing where the line runs. [All files](hidden.csv)

## Letters

[This part](ADDED.md) was added after the spacing result and before any letter score. It uses the [follow-up's comparison](../Followup/README.md) unchanged, 24 settings per scoring method.

| Slots | Word | Raw, common list | Centered, common list | Raw, larger list | Centered, larger list |
| --- | --- | ---: | ---: | ---: | ---: |
| 24-28 | MAJOR | 1 of 1,355 | 1 | 1 of 5,811 | 1 |
| 24-28 | WRECK | 548 | 851 | 2,462 | 3,659 |
| 9-15 | FINDING | 6 of 1,434 | 1 | 49 of 11,320 | 3 |
| 9-15 | REMAINS | 12 | 22 | 90 | 141 |
| 9-15 | VICTIMS | 165 | 82 | 1,145 | 505 |
| 30-32 | WHO | 4 of 655 | 65 | 9 of 1,008 | 102 |
| 30-32 | YOU | 108 | 171 | 166 | 267 |

These ranks use letters from the Dallas teletype. With letters from page 29, HAILS leads MAJOR on the larger list after centering. With page 52, LAJOS does and MAJOR is third. [All ranks, for each copy](ranks.csv)

## Known words planted in the memo's grain

The strip of paper between lines 2 and 4 is blank and has the same light, focus and grain as the disputed words. We planted real 1947 letters there, with the contrast of slots 24 to 28, and ran the same matcher. The [plan](IMPLANT-PLAN.md) was fixed first.

**How blurred is the typing?** Two answers.

- *From letter scores:* sigma 7.5. Planted letters then correlate with their best template at 0.467 and 0.464, against 0.472 on the memo. This was the planned choice. It is misled if the memo's typeface differs from the templates.
- *From the spectrum of the typing:* sigma 5.5 (5.0 to 6.5) with New Orleans letters and 4.5 (4.0 to 6.0) with page 29. This compares fine detail in 135 typed letters with the grain of blank paper and uses no template. [The plan](BLUR-PLAN.md) required a check on planted text. A first version with 28 letters failed it. The second passed and is used.

At sigma 5 planted letters reach 0.505. The memo's 0.472 falls short of that, which points to a different typeface or some other difference from the FBI pages.

| | Blur 7.5, page 5 | Blur 7.5, page 29 | Blur 5, page 5 | Blur 5, page 29 |
| --- | ---: | ---: | ---: | ---: |
| Single letters read correctly | 18% | 16% | 36% | 27% |
| Planted five-letter word first, raw, of 600 | 74 | 53 | 222 | 181 |
| MAJOR first when planted, raw, of 300 | 104 | 162 | 208 | 253 |
| MAJOR first when another word was planted, raw, centered, of 600 | 0, 3 | 0, 7 | 0, 0 | 0, 4 |
| WRECK as low as on the memo when planted, raw, centered, of 300 | 13, 6 | 8, 6 | 0, 0 | 0, 1 |
| VICTIMS as low as on the memo when planted, raw, centered, of 300 | 11, 6 | 108, 34 | 0, 0 | 1, 0 |
| REMAINS as low as on the memo when planted, raw, centered, of 300 | 169, 169 | 237, 231 | 44, 16 | 78, 86 |

By the rules in the plan, which use blur 7.5:

- MAJOR in first place does **not** count as informative, because planted words come first less than half the time.
- WRECK is **hard to reconcile** with the marks. VICTIMS and REMAINS are not. At blur 5 VICTIMS would be too.

The first rule was badly chosen. It measures how good the method is in general and not how much a result says about one word. So we planted [every one of the 5,800 candidates](SURVEY-PLAN.md) 20 times and counted how often MAJOR won by as much as on the memo.

| Blur | Letters | Rate when MAJOR is planted | Summed rate for all other words | Share for MAJOR |
| --- | --- | ---: | ---: | ---: |
| 5.5, measured | page 5 | 9.6% | 0.15 | **39%** |
| 6.5, upper end | page 5 | 5.4% | 0.40 | 12% |
| 4.5, measured | page 29 | 15.3% | 0.05 | **75%** |
| 6, upper end | page 29 | 8.7% | 0.15 | 37% |
| 7.5, from letter scores | page 5, page 29 | 2.6%, 4.1% | 0.55, 0.40 | 4.5%, 9.3% |
| 10 | page 5, page 29 | 0.5%, 1.3% | 0.75, 0.70 | 0.6%, 1.8% |

The last column is the chance that the word is MAJOR if every listed word was equally likely beforehand. It assumes that the marks are one listed five-letter word in letters like these. The summed rates rest on 1 to 15 events each, so the shares are rough. No single rival stands out. The runs at the measured blur were added after the blur was known.

[Blur measurement](blur.csv) · [Blur from letter scores](implant-blur.csv) · [All counts](implant.csv) · [Every trial at blur 7.5](implant-detail.csv) · Survey: [planned](survey.csv), [at the measured blur](survey-measured.csv) · Imitators: [planned](survey-words.csv), [measured](survey-words-measured.csv)

## The files

The library's site refuses requests, also from a normal browser. The Internet Archive holds all 23 files, captured on 8 May 2019 from `library.uta.edu/roswell/file/…`. The [page listing them](https://web.archive.org/web/20190506154627/https://library.uta.edu/roswell/ramey-memo), captured two days earlier, gives their names. Digests of the files used are in [summary.csv](summary.csv), first 16 digits, and in full for the three 70B files here:

```
d64724cffa5fa1928ea2849529696a4683e9ed8fed880e6272ccbefa8eee88d5  All-70B.tif
453dddd15aa018d4cdb0279111436497e876f4ae0ff1b922623d0ad8be69e05c  L-70B.tif
db74affaeef51eba355a8818037f41ee2e98d97880bed4954e201b2ae1a95a48  R-70B.tif
```

- **Format.** One channel, 8 bits, uncompressed. Full page 10,500 by 4,574 pixels at 1000 dpi, left 10,819 by 8,088 and right 10,995 by 7,337 at 800 dpi.
- **Scanner.** The headers name an E-ImageData ScanPro, a microfilm scanner, and its PowerScan software.
- **The B numbers are brightness.** The mean gray value rises in steps from 57 at 55B to 244 at 95B. About 3% of the pixels are pure white at every setting up to 85B.
- **Copy B.** At the scale of film grain it matches All-70B at 0.84 and copy A at 0.69. Renderings of the same scan match each other at 0.81 to 0.97. That fits an origin in the 2015 session and does not prove one. [Comparison](copies.csv)

The scans are credited to Kevin Randle, David Rudiak, Simon Schollum and Jerry Morelock, [CC BY-NC 4.0](https://kevinrandle.blogspot.com/2015/11/the-ramey-memo-copyright-issues.html). Photograph by J. Bond Johnson, Fort Worth Star-Telegram Collection, University of Texas at Arlington Libraries. [bands.npz](bands.npz) holds the aligned strip from three of the files and [paper.npz](paper.npz) the blank paper, for noncommercial research.

## Rerun

Python 3.12 with NumPy and Pillow. The tests need no download.

```sh
python Negative/test_negative.py
python Negative/spacing.py FOLDER All-70B
python Negative/letters.py words.txt american-english
python Negative/implant.py words.txt
python Negative/survey.py american-english
python Negative/survey.py american-english --measured
python Negative/blur.py
```

`FOLDER` holds the TIFF files. The two word lists are described in the [follow-up](../Followup/README.md#reproduction). The archive note asked for the existing control points. Those link copies A and B only, so the protocol used an automatic search instead. It was first tested on a tilted, mirrored and noisy version of copy A, which it recovered to within 0.1 pixel. The full-page search for the memo was rewritten once for speed before any scan was opened. Analysis by AI (Claude) for the author.
