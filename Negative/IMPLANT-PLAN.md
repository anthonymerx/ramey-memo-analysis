# Known words planted in the memo's own grain

Written 21 December 2026, after the spacing and rank results, before any planted word was scored.

## Why

The follow-up ranks words against clean or simulated letters. It cannot say how often the method is right on *this* photograph. The scan of the negative has blank paper right under the disputed words, with the same light, focus and grain. We can plant known words there and see what the method answers.

## Method

- **Place.** All-70B in the frame of copy A. Main strip: rows centred on y = 403, words starting from x = 1700 to 2600. Second strip as a check: y = 905, x = 1700 to 2400.
- **Letters.** Real 1947 letters from the New Orleans message (page 5) and, separately, from the telegram on page 29. Templates stay with the Dallas message, as in the follow-up. Each planted letter is a random example from the source page. Letters are 27 by 28 pixels at a pitch of 38.8, blurred, and neighbours overlap.
- **Darkness.** Each word is scaled so that its mean contrast, before grain, equals the mean contrast of slots 24 to 28 on All-70B.
- **Position error.** One random shift of up to 2 pixels each way per letter.
- **Blur.** Sigma 3, 5, 7.5, 10 and 12.5. The matched blur is the one whose average best-letter correlation is nearest to that of the marked slots of line 2.
- **Scoring.** The follow-up's matcher, two shears and three template sizes, averaged. Raw scores, and scores centred on the mean of each letter over the random words. Same common word list as the memo ranks.
- **Words.** 600 random words from the list, drawn once per blur and page, then 300 plantings each of MAJOR, WRECK, STORY, VICTIMS, REMAINS and FINDING. Seed 19470708.

## What will be reported

At every blur, for both pages:

1. How often the planted word ranks first, and in the first ten.
2. How often MAJOR ranks first when another word was planted. The same with a lead at least as large as on the memo.
3. How often WRECK, when planted, ranks as low as it does on the memo. The same for VICTIMS and REMAINS.

## Reading it

- MAJOR in first place counts as **informative** if, at the matched blur on both pages, planted words rank first at least half the time and MAJOR takes first place for other words less than 1% of the time.
- WRECK, VICTIMS or REMAINS is **hard to reconcile** with the marks if fewer than 5% of its own plantings rank as low as on the memo, at the matched blur on both pages, raw and centred.
- Otherwise the matter stays open, and that is the result.

**What it cannot settle.** The memo's machine and typeface are unknown. A fold, a tilt or uneven focus at the word itself is not modelled. A planted word is always in the list. The real one may not be, and may not be one word.
