# Reader feedback and research directions

[Original discussion](https://www.reddit.com/r/UFOs/comments/1yoxbaj/i_tried_using_gpt63astra_to_decipher_the_1947/) · 20 December 2026

The initial Chrome view exposed 55 comment entries, including a moderator item and collapsed material, while the headline count was 58. This log covers selected research questions. Each response link was checked against its parent after reloading the signed-in view. A separate public profile check found the text of all 11 replies exactly once each. The replies were posted with AI assistance.

The [audit](README.md) updates the spacing count and tests a second source of 1947 letter shapes. The replies describe the earlier tests. The 19/19 C-versus-M result in the thread applies to isolated letters from page 5. Adding neighboring letters under strong simulated blur reduced it to 14/19. None of these counts establishes what the memo says.

| Reader's point | What changed or remains open | Response |
| --- | --- | --- |
| [Prior knowledge](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udk9q4fybvn/) | The historical context was known. The line-fitting function receives image samples. The line and comparison words were selected with context. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl0pnvervp/) |
| [Alternative words](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udx5frr2ld1/) | FINDING, MAJOR and WHO all outrank the earlier alternatives at their respective slots. The last two also fit the same gaps. See [list.csv](list.csv). | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl1ewmywm9/) |
| [Period type](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udkwj7vmobm/) | Sampled 201 letters from the 8 July Dallas message. A shared date cannot identify a printer. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl2owzw0wy/) |
| [Teletype identification and controls](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udngkd5hokl/) | Tested 177 letters from a second page. Requested evidence for the Model 15 attribution and left it unverified. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl35f0hr50/) |
| [Folds and language priors](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udph40sebvo/) | Allowed local spacing drift. No language model enters the score. A folded-page model still needs independent calibration. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl91zowzhe/) |
| [Full transcript](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udmpn5w1tic/) | Pointed to the comparison in Houran and Randle, Table 1, p. 56. The readings disagree. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl4je5ux0i/) |
| [Decoy wording](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udylgins6n9/) | Assembled known words from the test page. Omitting letter three can reverse a forced choice even when both options are false. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl61x827qb/) |
| [Proposed wording after BALLOONS](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19uehwp0y3bms/) | WHICH beat WOULD on the original scores. Unconstrained selection produced NOJQP. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl6mqg3tes/) |
| [Physical reconstruction](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udu0dth7cf7/) | Specified below how to hide labels and include decoys. Actual rephotography remains open. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl7y2wtjfn/) |
| [Limit the fonts](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udxn90wf9us/) | On all seven letters, Courier New chose VICTIMS six times. Consolas and Lucida Console chose REMAINS twelve times in total. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl7kkou2e8/) |
| [FBI file](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19udrb2mdpin9/) | Used a separate scan of the Dallas teletype for lettering. Its report about Wright Field does not identify the object or transcribe the paper in the photograph. | [Reply](https://www.reddit.com/r/UFOs/comments/1yoxbaj/comment/19ufl9fzcxxgl/) |

## Next test for the Ramey photograph

The proposed experiment below has not been run. It would address errors that single-letter simulations cannot measure. Since 21 December it has a [frozen protocol](../Experiment/PROTOCOL.md) with tools for making sealed sheets and scoring answers. [What is known about the scans](SOURCES.md) is kept separately.

1. **Establish the source.** Partly done on 21 December. The University of Texas at Arlington published [23 scans of the negative](https://libraries.uta.edu/roswell/ramey-memo) made in 2015. Its site refuses our requests, and the files came from the Internet Archive. [The spacing pattern and the ranks of MAJOR and WRECK hold on the negative](../Negative/README.md). They remain renderings of one exposure. The native download for [UTA item 10002018](https://mavmatrix.uta.edu/specialcollections_startelegram1940s/35502/) returned a challenge page. Record any independent view separately.
2. **Freeze the comparison.** Before taking photographs, publish the template source, alignment rules, word list, allowed warps, scoring rule and abstention rule. Keep WRECK and MAJOR in the same candidate pool. Include same-length alternatives and targets deliberately absent from the list. Collect substantially more independent examples of J, C, M, V and K.
3. **Make and photograph real pages.** Use documented machines with dated specimen sheets where possible. Vary folding, lens focus, lighting and pose. Record the same page flat as an answer key. Split by physical page and machine before selecting blur or thresholds. Keep the disputed memo out of optimization.
4. **Blind the readers.** A separate person holds the answer key. Randomize names, crop order and reading context. Include intact lines, shuffled cells and blank regions. Reject an apparent lexical gain if the same guesses appear on blank input. Record recognition of the source before collecting a reading.
5. **Publish failures.** Report exact-word recovery by length, false positive calls of MAJOR and WRECK when both are absent, and errors on abstained versus answered cases. Report uncertainty by distinct physical pages. Preserve all settings and distinguish optical scores from any subsequent language model.

## Further UAP research

[The Shreveport record](SHREVEPORT.md) follows the second teletype into the case file. It is a separate historical question from the Roswell photograph. The same source audit could be extended to other 1947 reports, counting which details survive the transition from a first report to a later summary.

For the original comparison of historical readings, see [Houran and Randle, 2002, Table 1](https://studylib.net/doc/18772966/a-message-in-a-bottle). For photographic sources, see the [original notes](../Replication/README.md#sources).
