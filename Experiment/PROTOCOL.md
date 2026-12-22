# Blind test on folded pages

Frozen 21 December 2026, before any sheet was printed or photographed. Changes after this date go in the log at the end, with the reason.

## Question

When a line of 1947 lettering is as hard to read as the page in the Fort Worth photograph, how often does the matcher, or a person, name the right five-letter word? How often does either one report MAJOR or WRECK when neither is there?

The disputed photograph takes no part in this test. It is not used to choose settings, thresholds or words.

## Who does what

| Role | Has | Never sees before scoring |
| --- | --- | --- |
| Keeper | Secret seed, answer key | Photographs |
| Photographer | Printed sheets | Answer key |
| Reader or matcher operator | Cropped photographs, sheet codes | Sheets, seed, answer key |

One person may hold two roles only if neither is Reader. The Keeper publishes the digest of `answers.csv` before the first photograph is taken.

## Sheets

[make_targets.py](make_targets.py) builds 30 sheets from the letter samples of the 7 July New Orleans teletype and the 8 July Dallas teletype. A sheet uses one source only. Each has 14 rows of 52 slots. Rows 2 to 13 hold one target each, at slots 24 to 28.

| Target | Per sheet | In 30 sheets | Purpose |
| --- | ---: | ---: | --- |
| MAJOR | 1 | 30 | Recovery |
| WRECK | 1 | 30 | Recovery |
| Other word from [listed.txt](listed.txt) | 4 | 120 | Same-length decoys |
| Word from [unlisted.txt](unlisted.txt) | 3 | 90 | Right answer missing from the list |
| Blank | 1 | 30 | Letters read where there are none |
| Shuffled letters | 2 | 60 | Pull toward real words |

Both word lists use only the 23 letters present in both sources. Neither has Q, X or Z. Print at 100% (200 pixels per inch) on matte paper. If a documented 1947 machine becomes available, add at least 10 typed sheets with the same layout and report them separately.

## Photographs

- Photograph every sheet flat, as a record for the Keeper. This picture is not scored.
- Fold each sheet twice, hold it in one hand at an angle and photograph it at three focus settings and two lighting directions.
- Include a printed focus chart in the frame, outside the crop. It gives the blur without using the text.
- Assign sheets to calibration (10) or test (20) by the order of their codes, lowest first. All pictures of a sheet stay on the same side.

## Matcher

- Code and templates: the projection and correlation in `Followup/shapes.py`, unchanged. Templates always come from the page the sheet was not made from: Dallas letters for New Orleans sheets, New Orleans letters for Dallas sheets. [matcher.py](matcher.py) builds them. Report the two groups separately as well as together.
- Geometry: trace the row and fit pitch and phase with the five target slots hidden, as in `measure.hidden_fits`. Allow shifts of up to 4 pixels at a pitch of 38.8 and shears of 0 and 0.10. Nothing is adjusted for a single target.
- Candidates: the 120 words of listed.txt, equal weight.
- Main score: raw. The centered score is reported beside it and never replaces it.
- Blank rule: report blank if fewer than two of the five slots pass the contrast cutoff fitted outside the target.
- Missed row: report missed if the traced row strays more than half a line from the row number asked for.
- Abstention: abstain when the lead over the runner-up is below a threshold. Set it once on the calibration sheets, as the smallest value at which at most 5% of answers given are wrong. If no value achieves that, the matcher abstains on everything and the test reports so.

## Readers

At least three people who do not know the word lists. Each sees crops in a different random order, at one focus setting per target, without neighboring rows. They type what they see, or choose blank, abstain or missed. Before each session they say whether they recognize the source or have heard of the Ramey memo. Those answers are reported with the results. AI readers follow the same steps and are reported separately, with model name and exact prompt.

## Measures

[score.py](score.py) computes all of these. Intervals resample whole sheets, because rows on one sheet share a fold and a photograph.

| Measure | Definition |
| --- | --- |
| Exact recovery | Right word, over all words present. Abstentions and missed rows count as failures. |
| False MAJOR, false WRECK | Share of targets that are something else and were called MAJOR or WRECK |
| Accuracy when answering | Right word, over words answered |
| Omitted answers | Abstentions and missed rows, counted separately |
| Letters on a blank | Share of blank targets given letters |
| Pull toward words | Share of shuffled targets reported as a word in either list |
| Lexical gain | Exact recovery for listed words minus exact recovery for unlisted words |

Report each at every focus setting. Twenty test sheets give 220 targets that are not MAJOR. If none is called MAJOR, the upper 97.5% limit by sheet is 17%. Claims of a lower rate need more sheets.

## What the results can say

- **The MAJOR ranking carries no weight** at a given blur if the lower limit for false MAJOR is above 5%, or if letters are reported on more than 10% of blanks.
- **The matcher is useful** at a given blur if exact recovery of listed words is at least 80% with false MAJOR and false WRECK both at most 5%.
- **Otherwise the test is inconclusive** at that blur, and says so.
- No outcome identifies the words in the photograph. The test measures how far a reading of that quality can be trusted.

## Publication

Release the sheets, photographs, key, answers and scores together, whatever the result. Keep the first answer file from each reader unchanged.

## Log

*No changes yet.*
