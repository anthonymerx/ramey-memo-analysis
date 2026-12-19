# The Ramey Memo

**Testing two readings of the second line**  
Anthony Mercer · 17 December 2026 · Exploratory research note

[Read the paper (PDF)](Mercer-Ramey-Memo.pdf) · [Download the replication package (ZIP)](Mercer-Ramey-Memo.zip?raw=true) · [Methods and sources](Replication/README.md)

Does the page in Brig. Gen. Roger Ramey’s hand mention “victims”? Two published readings of the 1947 photograph propose **VICTIMS OF THE WRECK** and **REMAINS OF THE MATERIAL**. This study tests their spacing and letter shapes separately. The proposed words and locations were known in advance.

## What the photograph supports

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

Original text and analysis © 2026 Anthony Mercer. Third-party material retains its own [attribution and terms](Replication/README.md#sources).
