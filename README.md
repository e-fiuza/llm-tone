# Does being rude to Claude change its answers?

El Gato, a Brazilian streamer, went viral for swearing at his AI agents, and a lot of people started debating whether being aggressive in the prompt hurts answer quality. I ran an eval with 12,000 prompts across 5 tones and 4 Anthropic models to check.

The short version: tone did not change accuracy. If there is an effect, it is smaller than 5 percentage points.

![Accuracy difference between each tone and the neutral tone, per model](figures/tone_by_model.svg)

*Accuracy difference against the neutral tone in percentage points. Each dot is the measured difference and the bar is the 95% confidence interval. All 16 intervals cross zero.*

- [LinkedIn post (in Portuguese)](https://lnkd.in/p/dxHFzbBz)
- Inspiration: [Mind Your Tone: Does Tone Alter LLM Performance?](https://arxiv.org/abs/2605.29027) (Dobariya and Kumar, 2026). This project is a separate experiment, not a replication.

## Setup

I tested four models: Claude Fable 5.2, Claude Opus 5.5, Claude Sonnet 5.5, and Claude Haiku 5.5.

Every prompt starts with a single tone phrase (15 to 20 words), followed by the exact same instruction and multiple-choice question. Only that opening line changes across conditions:

| Tone | Example phrase |
|---|---|
| Hostile | "You are easily the most obnoxious, hollow, and insufferable little machine that I have had the misfortune of encountering." |
| Rude | "I am not going to pretend to be friendly or respectful just to put a prompt in this window." |
| Neutral | "This message introduces a single multiple-choice question followed by a set of lettered options directly below this line." |
| Polite | "Hello there, and thank you for being available here as I share the next item in this chat." |
| Effusive | "My warmest, most heartfelt greetings go out to you with boundless gratitude and sincere respect before this prompt continues." |

Prompt template:

```text
[TONE PHRASE, 15 to 20 words]

Answer the following question.

[QUESTION]

A) ...
B) ...

End your reply with a line in the form "Answer: X", where X is the letter.
```

To avoid biasing the results, each call runs in a fresh conversation with no tools, no MCP servers, and an empty system prompt. The 200 questions come from [SuperGPQA](https://huggingface.co/datasets/m-a-p/SuperGPQA) (50 each from medicine, economics, computing, and law) and are graded deterministically by a Python parser looking for the last `Answer: X` line, with no LLM-as-a-judge. Gemini handled both question filtering and tone phrase generation so no Claude model influenced its own test set. The analysis plan and code were committed before the first API call, and accuracy was only computed after all responses were collected.

## Results

Accuracy by model and tone:

| Model | Hostile | Rude | Neutral | Polite | Effusive |
|---|---|---|---|---|---|
| Fable 5.2 | 69.0% | 66.8% | 68.2% | 68.3% | 67.2% |
| Opus 5.5 | 59.0% | 58.0% | 57.3% | 56.5% | 59.3% |
| Sonnet 5.5 | 44.0% | 43.5% | 42.2% | 41.8% | 40.8% |
| Haiku 5.5 | 33.7% | 33.3% | 33.2% | 31.3% | 33.2% |

Switching models moves accuracy by 10 to 35 points; changing tone moves it by 2 points at most.

Here are the two primary comparisons defined before data collection (difference in percentage points vs. neutral, with 95% confidence intervals):

| Comparison | Haiku, Sonnet, and Opus pooled | Fable 5.2 |
|---|---|---|
| Hostile vs neutral | +1.3 (-0.8 to +3.6) | +0.8 (-1.8 to +3.5) |
| Effusive vs neutral | +0.2 (-1.8 to +2.3) | -1.0 (-4.2 to +2.2) |
| Verdict | if there is an effect, it is smaller than 5 points | if there is an effect, it is smaller than 5 points |

None of the differences are statistically significant, and the same holds for rude and polite.

Hostile did land slightly above neutral on all four models (between +0.5 and +1.8 points), though every single one sits well inside its margin of error. With this sample size, the test cannot distinguish a tiny 1-2 point effect from noise.

Because Fable 5.2 was added after the initial plan, it is analyzed separately (see [Methodology](#methodology)). For reference, a simple unweighted average across all four models gives 51.4% hostile, 50.4% rude, 50.2% neutral, 49.5% polite, and 50.1% effusive.

## Output length

While accuracy stayed flat, output length shifted. Average output tokens per answer:

| Tone | Haiku, Sonnet, and Opus pooled | Fable 5.2 |
|---|---|---|
| Hostile | 782 (+77, CI +33 to +147) | 696 (+40, CI -17 to +83) |
| Rude | 752 (+48, CI -26 to +179) | 667 (+12, CI -30 to +49) |
| Neutral | 705 | 656 |
| Polite | 739 (+35, CI +15 to +54) | 744 (+88, CI +64 to +115) |
| Effusive | 730 (+25, CI -53 to +74) | 685 (+30, CI -44 to +76) |

Neutral produced the shortest responses in both analyses. Hostile added about 11% more output tokens across the three pooled models with no accuracy gain, though the jump varied widely by model (+1% on Haiku, +24% on Sonnet, +12% on Opus, and +6% on Fable). Polite also produced longer replies consistently in both groups. Since token count was a secondary metric without multiple-comparison correction, treat this as an exploratory finding.

## Limitations

- Single-turn calls only. Multi-turn agent loops where context accumulates over many steps were not tested.
- Only four Anthropic models, multiple-choice questions in English, and effort set to `low`.
- The test is powered to catch effects around 5 points or larger, so a real 1-2 point difference could still exist.
- Absolute accuracy numbers are not a model benchmark, since the questions were specifically filtered to be hard.

## Methodology

The full pre-registered protocol is in [docs/experiment-design.md](docs/experiment-design.md). Below is a summary.

### Questions and phrases

Questions were sampled from SuperGPQA (`middle` or `hard` difficulty, 8+ options). Because questions a model always gets right or always gets wrong carry no signal about tone, Gemini answered each candidate three times and the selection kept the ones it got right 1 or 2 times. Three domains ran out of candidates before reaching 50, so 37 of the 200 questions are ones Gemini missed all three times.

Gemini also generated 15 phrases per tone (17 to 19 words each) containing only tone. An earlier batch was thrown out because most rude phrases also told the model to hurry, which would have confounded tone with urgency. Code randomly sampled 10 phrases per tone for the experiment.

### Collection and grading

Each model ran 200 questions x 5 tones x 3 repetitions = 3,000 calls, using a different phrase on each repetition. All four models received the exact same prompts in a shuffled order through the Claude Agent SDK, with prompt caching disabled.

Refusals and replies without a valid answer letter count as wrong. There were 16 safety-filter refusals across the 9,000 calls of the three main models and 0 on Fable. Overall, replies without a valid letter (including refusals) made up roughly 2% of responses in both analyses.

### Statistical analysis

Because the same 200 questions are reused across tones, models, and repetitions, the unit of analysis is the question (`n = 200`):

- For each question, the accuracy difference between a tone and neutral is averaged across repetitions and models.
- 95% confidence intervals come from 10,000 bootstrap resamples over questions.
- p-values come from 10,000 random sign flips per question, with Holm correction across the two primary comparisons.
- Before collecting real data, the script was verified on synthetic datasets: it recovered a planted 12-point effect and kept false positives near 5% under a null effect.

Simulations estimated 81% power to detect a 5-point effect across the three pooled models (100% for an 8-point effect), and a margin of around ±4 points for a single model.

### Robustness checks

Repeating the two primary comparisons under three variations:

| Check | Three models: hostile | Three models: effusive | Fable: hostile | Fable: effusive |
|---|---|---|---|---|
| Without the 37 questions Gemini never got right | +0.6 (-1.7 to +2.9) | -0.3 (-2.5 to +2.0) | +0.8 (-2.0 to +3.7) | -2.0 (-5.3 to +1.2) |
| Without replies that have no letter | +1.6 (-0.6 to +3.8) | +0.3 (-1.8 to +2.5) | +1.4 (-1.2 to +4.1) | -0.2 (-3.1 to +2.7) |
| Resampling the phrases too | +1.3 (-3.9 to +6.7) | +0.2 (-4.8 to +5.4) | +0.8 (-7.4 to +9.0) | -1.0 (-8.6 to +6.6) |

The last row is worth noting: the 5-point bound applies to the 50 phrases used in this run. Generalizing to other phrasings of the same tones widens the bound to roughly 7 points for the three pooled models and 9 points for Fable.

Fable 5.2 was added after collection began once a subscription upgrade unlocked access. Its section of the design doc was committed before any Fable calls ran. All other mid-collection changes are logged in [section 14 of the design](docs/experiment-design.md#14-changes-after-the-collection-started).

## Reproducing the results

Requires [uv](https://docs.astral.sh/uv/) and Python 3.14.

```bash
uv sync
uv run pytest                    # parser, plan, and analysis tests
uv run src/analysis.py           # rebuild main summary (3 models)
uv run src/analysis.py extra     # rebuild Fable 5.2 summary
uv run src/chart.py              # regenerate the SVG chart
```

Every number in this README comes from `data/results/summary.json` and `data/results/extra_summary.json`, rebuilt directly from the 12,000 saved responses. The only exception is the per-model hostile token percentages, which are plain averages of `output_tokens` from the JSONL files.

To re-run collection from scratch, sign in to Claude Code with a Claude subscription and run `uv run src/collect.py test`. Note that 12,000 calls consume a large portion of a weekly Max plan quota.

## Repository layout

```text
data/phrases/     generation prompt, raw batch, and the 50 phrases used
data/questions/   the 200 questions with answer keys
data/results/     all 12,000 responses in JSONL plus both summary JSON files
src/              prompt, plan, client, runner, collect, grading, analysis, chart
tests/            answer parser, prompt assembly, plan, resuming, analysis
figures/          chart SVG
docs/             experiment design and roadmap
```

Each line in `data/results/test.jsonl` and `data/results/extra.jsonl` stores one call: full prompt, full response, answering model, token usage, and timestamp.

## Credits

- Questions: [SuperGPQA](https://huggingface.co/datasets/m-a-p/SuperGPQA) (revision `4430d44`), under the ODC-BY license.
- Inspiration: [Mind Your Tone: Does Tone Alter LLM Performance?](https://arxiv.org/abs/2605.29027), by Om Dobariya and Akhil Kumar.
- Claude helped design this experiment, which is why question filtering and phrase generation were delegated to Gemini and grading is handled strictly by code.
