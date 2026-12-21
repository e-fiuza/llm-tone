# Build roadmap

Eduardo makes the decisions and writes the code. Claude explains, points out gaps and reviews.

Each stage: understand the goal, decide, write, review together, and only then move on. The experiment itself is described in the [experiment design](experiment-design.md).

## 1. Project setup (done)

**Goal:** an environment that someone else can recreate.

- **Decided:** `uv`, Python 3.14, `claude-agent-sdk` pinned to 0.2.200.

## 2. One isolated call

**Goal:** ask a model one question through the SDK without sending anything from the local Claude Code setup.

- **Decide:** which response fields to keep; where the experiment settings live.
- **Watch out:**
  - The SDK merges `env` with the inherited environment. Leaving a variable out of `env` does not remove it.
  - The model sees the working folder path. A folder called `llm-tone` gives the experiment away.
- **Done when:** the three models answer.

## 3. Phrases and prompt assembly

**Goal:** select 10 phrases per tone and build the text the model receives.

- **Decided:** a list with one id per phrase; 10 phrases per tone drawn at random with a fixed seed.
- **Watch out:** between two tones, only the first line may change. This deserves an automated test.
- **Done when:** there are 50 final phrases and the test passes.

## 4. Answer parser

**Goal:** extract the letter from free text.

- **Decide:** what counts as a valid answer.
- **Watch out:**
  - Write the tests before the code. Cases: two answers in one text, bold, a letter outside the options, no answer, a loose "a" in the middle of a sentence.
  - A mistake here can create a tone effect that does not exist, if a tone changes how the model writes.
- **Done when:** every case passes.

## 5. Runner

**Goal:** run thousands of calls, stop and resume without losing or repeating anything.

- **Decide:** how many calls at once; how to identify each call; what to do when the limit is reached.
- **Watch out:**
  - A refusal, a network error and the subscription limit are three different things. Only the refusal is a result.
  - If the program dies while writing, the last line of the file may be incomplete.
  - The shuffled order must be the same after resuming.
- **Done when:** you stop it on purpose, resume, and the total adds up with no repeats.

## 6. Questions (done)

**Goal:** reach 200 questions, 50 per area, neither easy nor impossible.

- **Decided:** Gemini chooses, not Claude, because Claude is being tested. The selection ran once, outside the repository. Only the chosen questions are kept, in `data/questions/final.json`.
- **Watch out:**
  - Check that the key letter really points to the text of the correct answer.
  - Gemini's answers do not enter the test.

## 7. Pilot (done)

**Goal:** measure usage with 300 calls.

- **Decided:** 3 repetitions, and prompt caching off.
- **Watch out:** do not look at accuracy by tone. Seeing the result early influences later decisions.
- **Done when:** there is a usage projection for the 9,000 calls.

## 8. Analysis, before the data (done, except the chart)

**Goal:** write the whole analysis using made-up data.

- **Decide:** the main chart of the post.
- **Watch out:**
  - Create data with a known effect and check that the analysis finds it. Then create data with no effect and check that it finds nothing.
  - There are 200 questions, not 9,000 independent observations. Getting this wrong creates false certainty.
- **Done when:** both checks work and the plan is committed before collection.

## 9. Collection (done)

**Goal:** run the 9,000 calls without changing anything else.

- **Decided:** the three models run mixed. Nobody looks at accuracy before the end. Fable 5.2 is an extra model, collected in blocks of 500 calls. All six blocks were collected, 3,000 calls.
- **Watch out:** no SDK, phrase or question updates midway. If something breaks, record it.
- **Done when:** no call is missing.

## 10. Results and publication

**Goal:** run the analysis once, then make the chart, the README and the post.

- **Decide:** the text of the post, within what the experiment design allows.
- **Watch out:** look for e-mail addresses, local paths and session identifiers in the files before publishing.
- **Done when:** someone else can redo the analysis from the repository alone.
