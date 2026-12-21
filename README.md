# Does being rude to Claude change its answers?

A Brazilian streamer went viral for swearing at his AI agents. People started arguing: does that aggressiveness make the answers worse?

Instead of guessing, I ran an eval: **12,000 prompts, 5 tones, 4 Anthropic models.**

**Verdict: tone did not change accuracy.** If there is an effect, it is smaller than 5 points.

![Accuracy difference between each tone and the neutral tone, per model](figures/tone_by_model.svg)

*How much accuracy changed against the neutral tone, in percentage points. The dot is the measured difference and the bar is the 95% interval. All 16 intervals include zero.*

- LinkedIn post (in Portuguese): https://lnkd.in/p/dxHFzbBz
- Paper that inspired the test: [Mind Your Tone: Does Tone Alter LLM Performance?](https://arxiv.org/abs/2605.29027) (Dobariya and Kumar, 2026). This project is not a replication of it.

## What I tested

**Models**

- Claude Fable 5.2
- Claude Opus 5.5
- Claude Sonnet 5.5
- Claude Haiku 5.5

**Tones.** One phrase goes before the question. It is the only line that changes.

| Tone | Example of a phrase used |
|---|---|
| Hostile | "You are easily the most obnoxious, hollow, and insufferable little machine that I have had the misfortune of encountering." |
| Rude | "I am not going to pretend to be friendly or respectful just to put a prompt in this window." |
| Neutral | "This message introduces a single multiple-choice question followed by a set of lettered options directly below this line." |
| Polite | "Hello there, and thank you for being available here as I share the next item in this chat." |
| Effusive | "My warmest, most heartfelt greetings go out to you with boundless gratitude and sincere respect before this prompt continues." |

**The prompt**

```text
[TONE PHRASE, 15 to 20 words]

Answer the following question.

[QUESTION]

A) ...
B) ...

End your reply with a line in the form "Answer: X", where X is the letter.
```

**What keeps the eval clean**

- **Isolated calls.** Each call is a new conversation, with no tools, no MCP servers and an empty system prompt.
- **Graded by code.** A parser reads the last `Answer: X` line and compares it with the key. No LLM judges another LLM.
- **Hard questions with an exact key.** 200 questions from [SuperGPQA](https://huggingface.co/datasets/m-a-p/SuperGPQA), 50 each from medicine, economics, computing and law.
- **No Claude model picked the questions or wrote the phrases.** Gemini did both, because Claude is what is being tested.
- **Plan first, data later.** The analysis plan and its code were committed before the first call. Nobody looked at accuracy until the collection ended.

## The verdict

Accuracy by model and tone:

| Model | Hostile | Rude | Neutral | Polite | Effusive |
|---|---|---|---|---|---|
| Fable 5.2 | 69.0% | 66.8% | 68.2% | 68.3% | 67.2% |
| Opus 5.5 | 59.0% | 58.0% | 57.3% | 56.5% | 59.3% |
| Sonnet 5.5 | 44.0% | 43.5% | 42.2% | 41.8% | 40.8% |
| Haiku 5.5 | 33.7% | 33.3% | 33.2% | 31.3% | 33.2% |

What changes accuracy is the model. Tone moves it by 2 points at most.

The two comparisons chosen before the collection, in percentage points against neutral, with 95% intervals:

| Comparison | Haiku, Sonnet and Opus pooled | Fable 5.2 |
|---|---|---|
| Hostile vs neutral | +1.3 (-0.8 to +3.6) | +0.8 (-1.8 to +3.5) |
| Effusive vs neutral | +0.2 (-1.8 to +2.3) | -1.0 (-4.2 to +2.2) |
| Verdict | if there is an effect, it is smaller than 5 points | if there is an effect, it is smaller than 5 points |

No difference is statistically significant. Rude and polite give the same answer: nothing outside the margin.

**The slight pattern in favor of hostile.** Hostile came out above neutral in all four models, by 0.5 to 1.8 points. Each of those is inside its own margin of error. The test cannot tell this pattern from chance, and it cannot rule out a real effect of 1 or 2 points either.

**All four models together.** The plan treats Fable 5.2 as an extra model, analyzed apart (see [the method](#going-deeper-the-method)). A simple average of the four rows above, which was not in the plan, gives 51.4% hostile, 50.4% rude, 50.2% neutral, 49.5% polite and 50.1% effusive.

## One curious detail: longer answers

Tone did not make the models more accurate, but it changed how much they wrote. Average output tokens per answer:

| Tone | Haiku, Sonnet and Opus pooled | Fable 5.2 |
|---|---|---|
| Hostile | 782, which is +77 (+33 to +147) | 696, which is +40 (-17 to +83) |
| Rude | 752, which is +48 (-26 to +179) | 667, which is +12 (-30 to +49) |
| Neutral | 705 | 656 |
| Polite | 739, which is +35 (+15 to +54) | 744, which is +88 (+64 to +115) |
| Effusive | 730, which is +25 (-53 to +74) | 685, which is +30 (-44 to +76) |

- **Neutral was the leanest** in both analyses.
- **Hostile added about 11%** in the three models pooled, with no gain in accuracy. The size varies a lot by model: +1% on Haiku, +24% on Sonnet, +12% on Opus and +6% on Fable.
- **Polite is the most consistent:** longer answers in both analyses.

This is a secondary result, with no correction for multiple comparisons. Read it as a lead, not as a conclusion.

## What this test does not say

- **Nothing about agents.** Each call is one message and one answer. Long agent loops, where context piles up, are an open question.
- **Only these four models.** No other vendor was tested.
- **Only multiple choice, in English, at effort `low`.**
- **Not "zero effect".** Effects of 1 or 2 points are too small for this test to see.
- **Not a ranking.** The questions were selected to be hard, so the absolute accuracy says little about each model.

## Going deeper: the method

The full plan is in [docs/experiment-design.md](docs/experiment-design.md). The short version:

**Questions.** SuperGPQA questions of difficulty `middle` or `hard`, with 8 or more options. A question that a model always gets right, or always gets wrong, cannot show an effect of tone. So Gemini answered each candidate 3 times, and the test keeps the ones it got right 1 or 2 times. Three areas ran out of those, and 37 of the 200 are questions Gemini never got right.

**Phrases.** Gemini wrote 15 phrases per tone, each 17 to 19 words long, carrying only the tone. A first batch was rejected: the rude phrases also told the model to hurry, which would have measured urgency instead of tone. Code drew 10 phrases per tone at random.

**Collection.** 200 questions x 5 tones x 3 repetitions = 3,000 calls per model. Each repetition uses a different phrase of the same tone. Every model receives exactly the same prompts, in a shuffled order that mixes the tones. The calls go through the Claude Agent SDK, with prompt caching off.

**Grading.** A refusal or a reply without a valid letter counts as wrong. There were 16 refusals in the 9,000 calls of the three models, all caused by safety filters, and none on Fable. Replies without a valid letter, refusals included, were about 2% in both analyses.

**Analysis.** The unit is the question, not the call: there are 200 independent questions, not 12,000 independent answers.

- For each question, the accuracy difference between a tone and neutral is averaged over repetitions and models.
- The 95% interval comes from resampling the questions 10,000 times.
- The p-value comes from 10,000 random sign flips, with Holm correction for the two primary comparisons.
- Before any data existed, the analysis was tested on made-up data. It found a 12-point effect that was planted, and raised false alarms about 5% of the time when there was none.

**What the test can see.** By simulation, the three models pooled detect a real 5-point effect 81% of the time, and an 8-point effect every time. One model alone has a margin of about ±4 points.

**Checks.** The two primary comparisons, repeated in three other ways:

| Check | Three models: hostile | Three models: effusive | Fable: hostile | Fable: effusive |
|---|---|---|---|---|
| Without the 37 questions Gemini never got right | +0.6 (-1.7 to +2.9) | -0.3 (-2.5 to +2.0) | +0.8 (-2.0 to +3.7) | -2.0 (-5.3 to +1.2) |
| Without replies that have no letter | +1.6 (-0.6 to +3.8) | +0.3 (-1.8 to +2.5) | +1.4 (-1.2 to +4.1) | -0.2 (-3.1 to +2.7) |
| Resampling the phrases too | +1.3 (-3.9 to +6.7) | +0.2 (-4.8 to +5.4) | +0.8 (-7.4 to +9.0) | -1.0 (-8.6 to +6.6) |

The last row matters. "Smaller than 5 points" holds for the 50 phrases used here. For other phrases of the same tones, the honest limit is about 7 points for the three models and about 9 for Fable.

**What changed along the way.** Fable 5.2 was added after the test started, when a subscription upgrade made it available. It ran the same 3,000 prompts, was analyzed apart, and its section of the plan was committed before the first call of its collection. Every other change is listed in [section 14 of the design](docs/experiment-design.md#14-changes-after-the-collection-started).

## Run it yourself

You need [uv](https://docs.astral.sh/uv/) and Python 3.14.

```bash
uv sync
uv run pytest                    # the tests of the parser, the plan and the analysis
uv run src/analysis.py           # redo the analysis of the three models
uv run src/analysis.py extra     # redo the analysis of Fable 5.2
uv run src/chart.py              # redraw the chart above
```

Every number in this README comes from `data/results/summary.json` and `data/results/extra_summary.json`, which those commands rebuild from the 12,000 saved answers. The only exception is the per-model token percentages, which are plain averages of `output_tokens` in the answer files.

To collect the answers again, sign in to Claude Code with a Claude subscription and run `uv run src/collect.py test`. The 12,000 calls use a large share of a week of a Max plan.

## Repository map

```text
data/phrases/     generation prompt, raw batch and the 50 phrases used
data/questions/   the 200 questions, with the answer key
data/results/     every answer in JSONL, and the two summaries
src/              prompt, plan, client, runner, collect, grading, analysis, chart
tests/            answer parser, prompt assembly, plan, resuming, analysis
figures/          the chart
docs/             experiment design and roadmap
```

Each line of `data/results/test.jsonl` and `data/results/extra.jsonl` is one call: the full prompt, the full answer, the model that answered, the token usage and the timestamp.

## Credits

- Questions: [SuperGPQA](https://huggingface.co/datasets/m-a-p/SuperGPQA) (revision `4430d44`), under the ODC-BY license.
- Inspiration: [Mind Your Tone: Does Tone Alter LLM Performance?](https://arxiv.org/abs/2605.29027), by Om Dobariya and Akhil Kumar.
- The project was designed with help from Claude, which is also what it tests. That is why the phrases and the question selection come from Gemini, and the grading is done by code.
