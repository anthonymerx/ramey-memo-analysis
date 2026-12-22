# Where the copies of the memo come from

Archive note · 21 December 2026

Every image of the memo text that we could trace starts from one negative, a 4 by 5 inch sheet exposed by J. Bond Johnson on 8 July 1947 and now at the University of Texas at Arlington. New scans can show more of that exposure. They cannot add a second one.

## Copies used in the measurements

| | Copy A | Copy B |
| --- | --- | --- |
| File | [memo.jpg](../Replication/original/memo.jpg), 2976 by 970 pixels | [fig81.jpg](../Replication/original/fig81.jpg), 2200 by 3300 pixels |
| Obtained from | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Gen_Ramey_Roswell_memo_1947.jpg), uploaded 9 March 2011, SHA-1 matches | Figure 10 in [Randle (2022)](https://doi.org/10.31275/20222635) |
| Path from the negative | Negative, then an enlarged print of about 20 times, then a flatbed scan, then JPEG | Not stated in the article |
| Evidence for the path | Commons credits roswellproof.com, page "Memo_HiRes_600dpi". [David Rudiak](http://www.roswellproof.com/methods.html) describes first-generation prints ordered from the university and scanned on an HP 3C, generally at 600 dpi. | None found |
| Check against our data | He reports letter spacing of 35 to 40 pixels at 600 dpi. The first paper measured 38.8. | Registered to A in the first paper |
| SHA-256 | `4eb309186f5d62ee5ededfc29635152db8a416e60d66210701b856d56af157cc` | `1bbf20f6794fcaefc44f7d335621f9bd65a5b7dd970e4408383db39a8794b5b4` |

Copy A has therefore been through a darkroom print as well as a scanner. Contrast between marks and gaps in A depends partly on how that print was exposed. Rudiak had one print made darker and another lighter. We found no record of which one became copy A.

## The April 2015 scans

The university allowed a new round of nondestructive scans of the negative at the end of April 2015. [Kevin Randle's account](https://kevinrandle.blogspot.com/2015/09/ramey-memo-update.html) names Martin Dreyer as the initiator, Brenda McClurkin as the contact at the library, and David Rudiak as a participant. It mentions dozens of scans and a photographic microscope. [A later post](https://kevinrandle.blogspot.com/2015/11/the-ramey-memo-copyright-issues.html) credits Randle, Rudiak, Simon Schollum and Jerry Morelock for scanning and gives the terms as CC BY-NC 4.0.

The [library's page](https://libraries.uta.edu/roswell/ramey-memo) offers 23 TIFF files in three groups. The site refuses our requests, so we used [an archived copy](https://web.archive.org/web/20190506154627/https://library.uta.edu/roswell/ramey-memo) from 6 May 2019. The Internet Archive also holds the files.

| Group | Names | Count | Resolution | Size of each |
| --- | --- | ---: | --- | ---: |
| Right side | Scanpro 55B to 85B, steps of 5 | 7 | 800 dpi | 76.93 MB |
| Left side | Scanpro 55B to 85B, steps of 5 | 7 | 800 dpi | 83.45 MB |
| Whole page | All 55B to 95B, steps of 5 | 9 | 1000 dpi | 45.8 MB |

- **Processing.** The page describes high dynamic range photography. Exposures were combined into stacks meant to reduce film grain, separate the base from the lettering and lift the letter tones. The files carry the headers of the scanner's own software, so they may be direct exports and not those stacks.
- **The B numbers are brightness.** The mean gray value of the full-page files rises in steps from 57 at 55B to 244 at 95B. They are renderings of one scan and count as one observation.
- **Format.** One channel, 8 bits, uncompressed. The headers name an E-ImageData ScanPro, a microfilm scanner, and its PowerScan software.

## Do any of these add independent evidence?

No. Copies A and B, the 2015 scans, the older prints and a drum scan mentioned by Rudiak all descend from the same exposure. Agreement among them tests reproduction and processing. It says nothing about what a second photograph would show. We found no account of another 1947 exposure with the text facing the camera, and we did not see the full set of negatives.

The 2015 scans still matter for one reason. They skip the darkroom print. If the five marks and the gap at position 29 come from the negative, they should survive in a scan of the negative. **They do.** [The test](../Negative/README.md) finds the full pattern in 81 of 81 settings.

## What is missing

- The original exposures behind the stacks, if they were kept.
- The scanner settings.
- The path from negative to copy B. Its film grain is closer to the 2015 scans than to copy A, which [fits an origin there](../Negative/README.md#the-files) without proving it.
- Item 10002018 in the [digital archive](https://mavmatrix.uta.edu/specialcollections_startelegram1940s/35502/) also blocks automated download.

## Before measuring a new file

These rules were set before we had the 2015 files, and the test followed them.

1. Record the SHA-256, bit depth and dimensions.
2. Choose the file before looking at the disputed positions. For the 2015 scans the choice was `All-70B`, `R-Scanpro-70B` and `L-Scanpro-70B`, the middle of the range.
3. Register it to copy A with the existing control points. Run the 81 spacing settings and the hidden-strip test unchanged.
4. Report it as another reproduction of one exposure.

One departure: the existing control points link copies A and B only. The [protocol](../Negative/PROTOCOL.md) replaced them with an automatic search before any scan was opened.
