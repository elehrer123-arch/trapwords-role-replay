# Why did the strongest AI word-game team win?

**Elliott Lehrer · November 2026**

A team of GPT-6 Astra agents scored **47 out of 48 points** in a 13-model Trapwords tournament. A match score mixes three skills. One player gives a clue, a teammate guesses the target, and opponents try to predict the words the clue-giver will use. A good way to separate those roles is to swap one at a time.

I replayed the opening clues on matched targets. In the subset where both teams’ models guessed both clues, the pooled advantage came from giving better clues. Individual opponents tell a more complicated story.

| Astra versus | Paired targets | Total gap | From giving clues | From guessing |
| --- | ---: | ---: | ---: | ---: |
| Claude Fable 5.1 | 17 | +20.6 | +23.5 | −2.9 |
| Claude Opus 5.5 | 11 | +18.2 | +13.6 | +4.5 |
| GPT-5.6 Sol | 13 | +3.8 | +3.8 | 0.0 |
| **Pooled** | **41** | **+14.6** | **+14.6** | **0.0** |

Numbers are percentage points of the replay score, rounded separately. These 41 pairs come from **six deals**. Resampling deals gives a descriptive 95% interval of +4.7 to +25.6 points for giving clues and −3.2 to +4.3 for guessing. The zero average hides variation and says little about equivalence.

## How the swap works

For each pair, both teams encountered the same target and room after swapping sides. Each opening clue was tested against both sealed lists of forbidden words. Four models independently guessed from the clue alone, without the game history.

An eligible clue earns half a point for each list it clears if the guess is correct. A wrong guess or an ineligible clue scores zero. Eligibility uses a lexical legality check and the original referee’s first-clue ruling. Hitting a trap is accounted for separately.

Write AB for the score when A gives the clue and B guesses. A is Astra. The clue contribution averages AA − BA and AB − BB, holding the guesser fixed each time. The guesser contribution averages AA − AB and BA − BB. Together these equal AA − BB.

Two wider comparisons use all 122 paired targets involving Astra.

- With the same four guessers on each clue, Astra’s clues scored 88.5% versus 60.9% for the matched opposing clues.
- Scoring each side’s forbidden list against both clues, Astra’s lists caught 56 of 244 openings and the opponents’ lists caught 25.

These are first-clue replays. They leave out later guesses, adaptation during play and other game mechanics. The scoring rules and lexical judgments matter.

## Reproduce the analysis

Run `python3 analyze.py` with Python 3.10+ and the standard library. The script reconstructs the standings, verifies the matched pairs and runs 4,000 whole-deal bootstrap draws with seed 791.

- [matchups.csv](matchups.csv) contains all 78 matchups, four games each across two deals with a side swap. A sole win earns one point. Shared wins and games where neither team won earn each side half a point. A fourteenth model completed only six games and is excluded throughout.
- [openings.csv](openings.csv) has two rows for each of 820 matched opening pairs from 156 deals. Pair and deal numbers identify repeated observations. The eligibility flag, two trap-hit flags and four guess-correct flags are binary. The last four column names correspond to Astra, Fable, Opus and Sol above. An own hit means the mirrored list from the clue-giver’s model would have caught its own clue.
- Model aliases in the wider standings include GPT-6 Luna, GPT-6.1 Terra, GPT-5.6 Luna, Claude Sonnet 4.6 and 5.5, Claude Opus 4.6, Gemini Flash 3.6 and 3.8, and Qwen 3.6 35B. These are the labels used during the run.

The release contains derived outcomes and analysis code. It excludes the deck, clue text, private run traces, model responses and game assets. Readers can change the scoring or sample definition but cannot independently adjudicate the underlying words from these files.
