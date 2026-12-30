# Study 2: 68 bugs that were merged, eight AI reviewers, ten reviews and another question

## How the bugs were chosen

1. `collect.py`: bug fixes since 1 June 2026 that change little code and add a test, in the 67 projects of `repos.txt`, and the commit that `git blame` names for the changed lines. 2,446 pairs in 54 projects.
2. `verify.py`: runs the tests of the fix on four versions. A bug counts as proven when they pass on the fix, fail just before it, fail the same way on the first commit, and do not fail that way before it. 776 pairs were tried, 137 were proven.
3. `select_bugs.py`: at most three per project, at least two days alive, newest first. 68 bugs in 35 projects. The median bug lived 85 days. Two proven ones were left out by hand: one fix moves a date that had been announced later, and one failure came from the test setup.

In 21 of them the code worked before, in 47 the bug came with new code.

## The reviewers

`review.py` sends title, code changes and test changes, and asks for a verdict and up to five bugs. The five small models run with `serve.sh`: gpt-oss-20b (MXFP4), Devstral Small 2 24B, Gemma 4 26B, Qwen3.6 35B and Nemotron 3 Nano 30B (all Q4_K_M).

The three hosted models got the same text in batches: [the task](hosted_reviewers/TASK.md), `hosted_reviewers/make_batches.py` and `import_answers.py`. They ran as agents in Claude Code that may only read the batch and write the answer. One of the 24 agents wrote its answer with a shell command instead, and a few said that some findings also rest on what they know about the library.

Sonnet and Opus read everything a second time: the same task and text, shuffled with another seed, so that every patch had other neighbours. Two of these 16 agents used the shell to write or search the batch file. `second_run.py` shows what the second run adds.

Then both read everything a third time with [another question](hosted_reviewers/TASK_OTHER_QUESTION.md), in the same batches as the second run. The question was written after seeing that most of the missed bugs came with new code. A few of these 16 agents said that some findings rest on what they know about a library, and one had a vague memory of the later version of one patch.

## The labels

A finding counts when a developer who fixes what it describes would also have fixed the bug. `labels.py` and `labels_hosted.py` list every finding that counts, and the doubtful ones. `analyze.py` also shows the result with all doubtful labels set to no and to yes.

## Tables in `data`

| file | what is in it |
|---|---|
| `bugs.csv` | the 68 bugs, with links to both commits and one line on what went wrong |
| `reviews.jsonl` | the 1,088 answers of the first run |
| `same_bug.csv` | every finding on a first commit, and whether it names the bug |
| `second_run.jsonl`, `second_run_same_bug.csv` | the same for the second run of Sonnet and Opus. These findings were labelled without seeing which model wrote them |
| `other_question.jsonl`, `other_question_same_bug.csv` | the same for the run with the other question |
| `blind_labels.csv` | the labels of a fresh reader (a Claude model) for all complaints of Opus and Sonnet about the first commits, mixed, without model and run. On the first two runs it agrees with the labels above in 274 of 286 |
| `complaints_tried.csv` | the 25 different complaints of the hosted reviewers about 18 fixes, in which run they came up, and what happened when they were tried (`try_complaints.py`, `try_other_question.py`) |
| `complaints_small.csv` | the 91 complaints of the small reviewers about 41 fixes, tried the same way (`complaints_small/`, one script per number, run on a checkout of the fix and of the commit before it). The scripts were written and judged by a Claude model |
| `static.csv`, `existing_tests.csv` | what mypy, pyright, ruff and the project's own tests say |
| `bug_by_check.csv`, `table.csv` | the summary, written by `analyze.py` |

Run `python analyze.py data` and `python second_run.py data` to get the results again. The numbers of the search (pairs, tried, proven) and the costs come from the working files, which are too large to publish.

The scripts run other people's code. Use a container, as here: the folder of this file mounted at `/code`, a work folder at `/lab`.
