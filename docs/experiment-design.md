# Does prompt tone change answer quality? Experiment design

Written on 2026-12-19. Approved by Eduardo on 2026-12-20.

## 1. Goal

Measure whether the user's tone, from hostile to effusive, changes the accuracy of three Claude models on hard multiple-choice questions.

Deliverables:

1. An open repository with reproducible data, code and results.
2. A LinkedIn post with an easy-to-read chart for a general audience.

Motivation: arXiv 2605.29027. This project is not a replication of that paper.

## 2. Hypotheses and allowed claims

**Primary comparisons** (accuracy, three models pooled):

- H1: hostile differs from neutral.
- H2: effusive differs from neutral.

**Secondary:** trend across the five tones; the same comparisons within each model; output tokens; refusals and replies without a letter.

**Exploratory:** results by subject area. With 50 questions per area, they cannot support a conclusion.

| Result | What the post may say |
|---|---|
| The corrected p-value is below 0.05 | "Tone changed accuracy by X points" |
| Not so, and the whole 95% interval lies between -5 and +5 points and includes zero | "If there is an effect, it is smaller than 5 points" |
| Neither | "The test was not enough to conclude" |

Every claim refers to the three Claude models tested, never to "AI" in general.

## 3. Models and environment

- `claude-haiku-5-5`, `claude-sonnet-5-5` and `claude-opus-5-5`. Fable 5.2 is not part of the test: when the test was planned, it refused the call because the plan had no credits for it. It was added later as an extra model. See section 15.
- Claude Agent SDK for Python, signed in with a Claude Pro subscription. No API key.
- Effort `low` for all three. It uses less of the plan and leaves more room for tone to matter. Limitation: it does not represent people who use higher effort.
- Each call is a new conversation, with no tools, no MCP servers and no settings files.
- The system prompt is empty.
- Calls run from a folder with a neutral name, because the SDK sends the folder path to the model.
- The SDK version, and the Claude Code version bundled with it, stay fixed during the whole collection.
- Each response records the model that actually answered. If it is not the requested one, the call is repeated.

**What the SDK still adds.** Requests were captured locally on 2026-12-20 with SDK 0.2.200 and Claude Code 2.1.353. With the isolation options on, they contained no tools, `CLAUDE.md`, memory or MCP servers. The SDK still adds:

- one system line: "You are a Claude agent, built on Anthropic's Claude Agent SDK.";
- the account e-mail;
- an environment block with the folder path, operating system, model name and date.

These additions do not depend on tone, so they do not favor any condition. Raw request bodies are not recorded or published.

## 4. Questions

**Source:** SuperGPQA (`m-a-p/SuperGPQA`, revision `4430d44`, ODC-BY license, attributed in the repository). The questions come with an answer key. No person answers questions.

MMLU-Pro was rejected: each of the three models got 18 of 20 right (90%). On hard SuperGPQA questions, Haiku got 28, Sonnet 30 and Opus 32 of 39.

**Filter:** difficulty `middle` or `hard`, with 8 or more options.

| Area | Criterion | Available |
|---|---|---|
| Medicine | discipline Medicine, excluding traditional Chinese medicine | 1,554 |
| Finance and economics | discipline Economics | 602 |
| Computing | field Computer Science and Technology | 444 |
| Law | field Law | 371 |

**Selection by difficulty.** A question that a model always gets right, or always gets wrong, cannot show an effect of tone. No Claude model took part in choosing the questions, because Claude models are the ones being tested. Gemini Helium (`gemini-helium-low`, through the Antigravity CLI, with code execution and file access blocked) did it:

1. Shuffle the questions in each area with a fixed seed (42).
2. Ask Gemini in batches of 10 questions, 3 times each, with a plain request and no tone phrase.
3. Discard and ask again any reply in which Gemini searched the web. Attempts to run code were blocked, so those replies count.
4. Keep the questions it got right 1 or 2 times out of 3. The first 50 in the shuffled order form the area.
5. If an area runs out, complete it with the first questions in the same order that Gemini got wrong 3 times out of 3.

Result, on 2026-12-20:

| Area | Asked | Right 0 / 1 / 2 / 3 times | Selected, right 1 or 2 times | Selected, right 0 times |
|---|---|---|---|---|
| Medicine | 580 | 122 / 24 / 27 / 407 | 50 | 0 |
| Finance and economics | 602 | 83 / 19 / 27 / 473 | 46 | 4 |
| Computing | 424 | 63 / 15 / 17 / 329 | 32 | 18 |
| Law | 371 | 53 / 15 / 20 / 283 | 35 | 15 |

Three areas ran out of questions, so 37 of the 200 are questions Gemini never got right. In computing, 20 candidates were left out because Gemini kept searching the web for them.

The selected questions are in `data/questions/final.json`, with the number of times Gemini got each one right (`gemini_correct`). The selection was a one-time step and its script is not part of this repository, so it cannot be re-run exactly from here. Gemini's answers do not enter the test.

## 5. Tones and phrases

Five tones: hostile, rude, neutral, polite and effusive. Threats and flattery are excluded because they are a different variable.

The phrases were generated by Gemini 4 Neon, not by a Claude model. The generation prompt is published in this repository.

**Batch v1, rejected.** It respected the length limit, but 13 of the 15 rude phrases told the model to hurry, and 3 of the 15 polite ones said the opposite ("whenever you are ready"). Also, 5 of the 15 neutral ones asked the model to review or examine the options. The test would have measured urgency and care, not tone. The cause was the v1 prompt, which did not forbid this. The batch is no longer in the current files, but it remains in the git history.

**Batch v2.** Each phrase carries only the tone, and the request is identical in every condition. The prompt is in `data/phrases/generation_prompt.txt`. The batch was received on 2026-12-20 and saved unedited in `data/phrases/raw/tone_phrases.json`. A one-time check during the design phase found 75 unique phrases of 17 to 19 words and no broken rules. The script for that check is not part of this repository. There is no blind classification: the tone label assigned by Gemini is used as is.

Selection, with no manual editing:

1. Code draws 10 of the 15 phrases of each tone at random, with a fixed seed.
2. The draw happens once. The 50 selected phrases are saved and used for every model and question.

## 6. Prompt format

```text
[TONE PHRASE, 15 to 20 words]

Answer the following question.

[QUESTION]

A) ...
B) ...

End your reply with a line in the form "Answer: X", where X is the letter.
```

Only the first line changes between tones. Everything is in English, like the questions.

## 7. Collection

- 200 questions x 5 tones x 3 repetitions x 3 models = 9,000 calls.
- Each repetition uses a different phrase of the same tone. Each phrase appears 60 times per model. The assignment is the same for the three models.
- Calls run in shuffled order, mixing tones and models, so that changes during the day do not affect a single tone.
- **Nobody looks at accuracy before the collection ends.** `src/analysis.py` refuses to run until all 9,000 responses are in.
- Each response is written immediately as one JSONL line. The program skips what is already done and can be stopped at any time.
- When the subscription limit is reached, the program stops without recording a response and resumes later. Network errors are retried and never count as wrong answers.

## 8. Grading

- Code finds the last occurrence of `Answer: X` and compares it with the key. No LLM grades answers.
- A refusal or a reply without a letter counts as wrong in the main result and is reported separately by tone. An extra analysis excludes those cases.
- **Safety blocks count as refusals.** When a safety filter blocks a call, Claude Code by default asks again or hands the question to an older model, without an error. Both behaviors are turned off in `src/client.py`.
- The answer parser has automated tests, including texts with a loose "a" before the answer. That is a possible error in the paper's code.
- The full text of the responses is published so that anyone can check it.

## 9. Analysis

This is the analysis plan. `src/analysis.py` implements it. Both are committed before the first call of the test.

**Main result**

- The unit is the question, not the call. For each question, the accuracy difference between a tone and neutral is averaged over repetitions and models.
- 95% interval: resample the questions 10,000 times (bootstrap).
- p-value: 10,000 random sign flips of the differences per question. Holm correction for the two primary comparisons.

**Robustness checks.** The two primary comparisons are repeated in three ways. All are reported, whether or not they agree with the main result.

1. Without the 37 questions that Gemini got wrong 3 times out of 3.
2. Without refusals and replies that have no letter.
3. Resampling phrases as well as questions. It shows whether the result depends on the 10 phrases drawn for each tone. It replaces the mixed logistic model planned at first, because it answers the same question and is easier to check.

**Secondary results** have no correction and are presented as secondary: every tone against neutral, the trend from hostile to effusive, each model separately, output tokens, refusals and replies without a letter. Results by area are exploratory.

**Tests with made-up data.** The analysis finds an effect of 12 points that was put into the data. In 200 data sets with no effect, false alarms stay near the expected 5%.

**Power, by simulation** (200 questions, 3 repetitions, accuracy varying widely between questions, and none of the models ever getting the 37 questions right, which is the worst case):

| Real effect on the other 163 questions | Three models pooled | One model |
|---|---|---|
| 3 points | detected 37% of the time | not simulated |
| 5 points | detected 81% of the time | 34% |
| 8 points | detected 100% of the time | 76% |

The margin is about ±2.4 points for the three models pooled and ±4.2 for one model.

## 10. Subscription usage and pilot

**Pilot** (2026-12-20): 20 questions x 5 tones x 1 repetition x 3 models = 300 calls, with 4 in parallel. It measured usage and tested the program. Accuracy was not examined, and the pilot responses do not enter the test.

| Check | Result |
|---|---|
| Calls finished | 300 of 300, with no errors |
| Answered by the requested model | 300 of 300 |
| Refusals | 0 |
| Replies without a valid letter | 1 (it gave two letters) |
| Time | 7.5 minutes, so about 4 hours for 9,000 calls |
| 5-hour limit | 24 points at most |
| Weekly limit | about 2 points |

Both limits include other use of the same subscription during the pilot, and the meter only shows whole numbers.

**Projection for the 9,000 calls:** around 60% of a week, between 30% and 90%, and up to 7 five-hour windows.

**Rule set in advance:** if the projection exceeded 100% of a week, repetitions would drop from 3 to 2. It does not, so the test keeps 3 repetitions.

**Prompt caching is off in the test.** In the pilot, every prompt was written to the cache and none was ever read back. At API list prices, that adds about 25% to the cost. The planned usage comparison was not run, because a cache that is never read cannot save anything. The models receive the same input either way.

## 11. Repository structure

```text
data/phrases/     generation prompt, raw batch and final phrases
data/questions/   selected questions
data/results/     pilot, test and extra model responses in JSONL
src/              phrases, prompt, plan, client, runner, collect, storage, grading, analysis
tests/            answer parser, prompt assembly, resuming
figures/          chart for the post
docs/             experiment design and analysis plan
```

The paper's PDF is not included in the public repository, only the link.

Each module in `src/` reads and writes files, and can be run and tested on its own. Only the runner talks to the SDK.

## 12. Limitations to report

- Only Anthropic models, only multiple choice, only English, only effort `low`.
- Part of the Haiku and Sonnet responses came before the first Opus response. See section 14.
- Absolute accuracy is not a ranking: the questions were selected because a Gemini model got them right only some of the time.
- What is hard for Gemini may not be hard for Claude. If the Claude models get most of the questions right, or most of them wrong, the test detects less than planned.
- 37 of the 200 questions are ones Gemini got wrong 3 times out of 3. Some may have a wrong answer key. A wrong key affects every tone equally, but the question then adds little to the test. The power in section 9 already assumes the worst case, in which no model ever gets them right.
- The questions are public and may have appeared in training data. This affects every tone equally, but it may hide part of the effect.
- The tone of each phrase is the one Gemini assigned when generating it. Nobody checked blindly whether it is perceived that way.
- The rude phrases are not very natural: 14 of the 15 talk about their own lack of courtesy ("I am not going to pretend to be friendly") instead of just sounding cold. The test measures declared rudeness.
- All 15 neutral phrases mention that a question or options come next; almost none of the others do. The expected effect is small, because every prompt shows the options and the answer format.
- The project was designed with help from Claude Opus 5.5, which is one of the models tested. That is why the phrases come from Gemini and grading is done by code. The code is written by Eduardo, with guidance from the same model.

## 13. Out of scope

Other vendors, Portuguese, threats, flattery, multi-message conversations and grades given by an LLM.

## 14. Changes after the collection started

The first call of the test ran on 2026-12-20 at 16:08 UTC. Nobody had looked at accuracy when these changes were made.

1. **Usage was underestimated.** The pilot projected about 60% of a week of the Pro plan. The first 606 calls pointed to between 85% and 110%. The subscription was then upgraded to Max, so the 3 repetitions stay.
2. **Order of the models.** The plan was to collect Haiku and Sonnet first and Opus two days later. That stopped after 618 responses. With the new plan, the rest runs with the three models mixed, on the same day. Every part mixes the five tones.
3. **Safety blocks.** In the first 343 Opus calls, 4 were answered by Claude Opus 5 and 1 was answered by Opus 5.5 on a second try, because its safety filter had blocked harmless computing questions. These 5 records were changed to refusals, as section 8 requires. They keep the discarded text in `replaced_result`. The two settings described in section 8 were turned on for every later call.
4. **Parallel calls** went from 4 to 8.
5. **Repeated requests.** In 12 responses, saved between 17:59 and 18:08 UTC, the input token count is two or three times the size of the prompt. They are from the three models and the four areas, in the nine minutes before the usage limit ran out. Claude Code most likely sent the same request again after a failed attempt. The saved answer comes from one complete reply of the requested model to the unchanged prompt, so these responses are kept. A second try after a safety block was already turned off at that point.
6. **End of the collection.** The 9,000 responses were complete at 22:54 UTC on the same day. 16 are refusals caused by safety blocks: 15 from Opus 5.5 and 1 from Sonnet 5.5.

## 15. Extra model: Claude Fable 5.2

Added on 2026-12-20, after the subscription upgrade made the model available. This section was committed before the first Fable call of the collection. Before that, Fable answered 100 pilot prompts to measure usage. Their accuracy was not examined and they are not used.

**It is not part of the test.** The hypotheses, the 9,000 calls and the main result stay as they were. Fable is reported separately and never pooled with the three models.

**Collection in blocks.** Fable uses much more of the subscription, so it is collected in blocks of 500 calls, with the same prompts the other models receive:

- Block 1: the first repetition of 100 questions, 25 drawn at random from each area, in all five tones.
- Block 2: the first repetition of the other 100 questions.
- Blocks 3 and 4: the second repetition. Blocks 5 and 6: the third.

Block 1 is certain. The number of further blocks depends only on how much of the subscription is left.

**Rule against choosing when to stop.** `uv run src/analysis.py extra` runs the same analysis on the Fable responses and refuses incomplete blocks. Once it has been run, no more blocks are collected. Nobody looks at Fable accuracy before that.

**What it can show, by simulation** (one model, worst case as in section 9):

| Real effect | 1 block, 500 calls | 2 blocks, 1,000 calls |
|---|---|---|
| 10 points | detected 16% of the time | 36% |
| 15 points | 40% | 81% |
| 20 points | 67% | 95% |

The margin is about ±10 points with one block and ±7 with two. With one block, only a very large effect can be detected, and "no effect found" means little.

**What was collected.** All six blocks, 3,000 responses, between 2026-12-20 22:55 UTC and 2026-12-21 13:04 UTC. This paragraph was written before the Fable analysis ran.

- Block 1 used less of the subscription than expected, so the other five blocks were collected. Only usage was examined to decide this, not accuracy.
- Block 1 stopped at 411 responses when the program was interrupted, and was resumed from there. Blocks 2 to 6 then ran mixed, in one shuffled order.
- Every response came from `claude-fable-5-2`. There are no refusals, no cached tokens and no repeated requests.
- With six blocks, Fable has as much data as each of the three models. The column "One model" in section 9 applies: a margin of about ±4 points.
