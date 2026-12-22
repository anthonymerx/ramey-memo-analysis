# The Ramey Memo

**Testing two readings of the second line**  
Anthony Mercer · 17 December 2026 · Exploratory research note

[Read the paper (PDF)](Mercer-Ramey-Memo.pdf) · [Download the replication package (ZIP)](Mercer-Ramey-Memo.zip?raw=true) · [Methods and sources](Replication/README.md)

Does the page in Brig. Gen. Roger Ramey’s hand mention “victims”? Two published readings of the 1947 photograph propose **VICTIMS OF THE WRECK** and **REMAINS OF THE MATERIAL**. This study tests their spacing and letter shapes separately. The proposed words and locations were known in advance.

## Updates since the first note

**21 December: a scan of the negative.** The marks and gaps at positions 23 to 33 appear in all 81 settings on a 2015 scan made [from the negative itself](Negative/README.md). MAJOR still ranks first of 1,355 there and WRECK 548th or lower. The result does not come from the darkroom print. We then [planted known words in the memo's own grain](Negative/README.md#known-words-planted-in-the-memos-grain). MAJOR comes out as a serious candidate that is not established: a chance of 39 or 75% at the measured blur and 5 or 9% at a softer one, if every listed word was equally likely and the type resembles the FBI's. WRECK fits badly.

**20 December: what fits the five marks?** Readers suggested testing **MAJOR** in the five positions assigned to WRECK. MAJOR scored higher head to head with every set of 1947 letter samples. Against 5,811 candidates it ranked first on raw scores and second after centering with each of three 1947 pages. [Hiding the disputed region before tracing the line](Followup/README.md#what-survives-a-change-in-geometry) showed how much the spacing result depends on locating the text. The memo remains unresolved. The 17 December paper and package remain unchanged.

[Follow-up note (PDF)](Followup/Ramey-follow-up.pdf) · [Data and code](Followup/README.md) · [Package with everything (ZIP)](Ramey-follow-up.zip?raw=true) · [Reader suggestions and further tests](Followup/FEEDBACK.md) · [Where the copies of the memo come from](Followup/SOURCES.md) · [Protocol and tools for a blind test on folded pages](Experiment/PROTOCOL.md)

**The 1947 files.** A [separate archive note](Followup/SHREVEPORT.md) follows the New Orleans FBI message into the Shreveport case file and looks at three photographs missing from a card-only search. [An audit of all 102 cases from June to December 1947](Followup/PHOTO-INDEX.md) finds that the cards point to three of six sets of photographs. Whenever a recovered object was photographed, the card says No.

## What the original study found

**Spacing.** In two reproductions of the same photograph, all 81 measurement settings per copy detected five marks after the proposed OF THE. WRECK fits those positions. So does STORY, a control chosen to preserve the spacing. The alignment assumed by the MATERIAL reading conflicts with three positions in the tested span.

**Letter shapes.** With all seven positions included, 25 of 36 template settings favored REMAINS. Omitting the third position (C or M) was the only single omission that reversed the mean ranking. All 36 settings then favored VICTIMS. There is no independent reason to discard that position.

**Uncertainty.** Both reproductions share one exposure. Repeating a measurement with different settings tests sensitivity. It cannot establish that either proposed reading is correct.

| Test | Figure | Measurements |
| --- | --- | --- |
| Photograph and competing readings | [Abstract](Mercer-01-Abstract.png) | [Source images](Replication/original/) |
| Word boundaries | [Spacing](Mercer-02-Spacing.png) | [Counts by position](Replication/position-counts.csv) |
| Letter comparisons | [Sensitivity](Mercer-03-Sensitivity.png) | [By typeface](Replication/font-sensitivity.csv) · [By omission](Replication/letter-omissions.csv) |
| Same-length alternatives | [Controls](Mercer-04-Controls.png) | [All 27 comparisons](Replication/word-comparisons.csv) |

[Text descriptions of the four figures](Alt-text.txt)

## Reproduce the results

From the repository root, with Python 3.9 or later and NumPy installed, run

```sh
python Replication/study_check.py
```

The offline check verifies the file hashes and reproduces the tables from the supplied samples and letter scores. For a full run from the two JPEGs, see the [image processing instructions](Replication/original/README.md). The [replication notes](Replication/README.md) document the assumptions, source credits and optional word-list check.

## Terms

Copyright © 2026 Anthony Mercer where applicable. Original code and tests are available under the [MIT License](LICENSE). Original text, tables and charts are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse, adaptation and independent testing are welcome.

The photograph, the scans and everything cut from them keep their own terms. That includes the image files, the pixel arrays (`.npz`) and the figures that show the memo. Copy B and the 2015 scans are CC BY-NC 4.0. See the [sources](Replication/README.md#sources) and the [scan credits](Negative/README.md#the-files).
