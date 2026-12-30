# What gets past review

Many teams now let an AI review every pull request. When something slips through, the easy answer is one more reviewer. This repository measures what that buys, on bugs that were really merged.

**68 bugs, each read ten times by AI reviewers. 36 got past all ten.**

The first good reviewer caught 25. Everything added after it, nine more reviews, brought 7 more bugs.

A commit to SymPy, "Make rs_cos_sin 2.5x faster", also made `cos(0)` equal to 0 in that function:

```python
if not p:
    return R(0), R(0)     # cosine and sine of zero. The fix, 467 days later: R(1), R(0)
```

It came in with a pull request and the tests passed. Of the ten reviews, four saw it, all by the two larger models.

## The test

68 bugs in 35 open-source Python projects, from isort to SQLAlchemy. Each one was merged between March 2024 and December 2026, and fixed between June and December 2026 with a test that proves it. Every reviewer read two patches per bug and was not told which is which: the first commit, which brought the bug, and the later fix. (The titles were visible, and every fix has a word like "fix" or "crash" in its title, against 31 of the 68 first commits. That may keep the complaints about fixes low.) A catch counts only when the reviewer describes the bug that was fixed later. "Something looks wrong here" is not enough.

What each further review adds, starting with the best one:

| | bugs caught, of 68 | complaints about the 68 fixes |
|---|--:|--:|
| **Claude Opus 5.6** | **25** | 8 |
| + Opus again, patches in another order | 27 | 8 |
| + Claude Sonnet 5.6 | 28 | 11 |
| + Sonnet again | 29 | 11 |
| + Claude Haiku 5.5 | 30 | 14 |
| + five small models on a laptop | **32** | **46** |

Each on its own:

| reviewer | bugs caught, of 68 | complaints about the 68 fixes | cost per patch |
|---|--:|--:|--:|
| Claude Opus 5.6, first and second run | 25, 26 | 8, 7 | $0.14 |
| Claude Sonnet 5.6, first and second run | 22, 22 | 8, 6 | $0.04 |
| Claude Haiku 5.5 | 13 | 5 | $0.02 |
| Qwen3.6 (35B) | 8 | 9 | own laptop |
| gpt-oss-20b | 7 | 13 | own laptop |
| Gemma 4 (26B) | 4 | 10 | own laptop |
| Nemotron 3 Nano (30B) | 4 | 33 | own laptop |
| Devstral Small 2 (24B) | 0 | 0 | own laptop |
| the five small ones together | 10 | 41 | |

- **Asking again brings little.** Opus found 24 of the same bugs in both runs. The second run added 2, for the same money again. For Sonnet it added 3.
- **The size of the first reviewer matters more than their number.** Haiku alone caught about as many as the five small ones together, 13 and 10, and complained about 5 fixes, not 41. Between Sonnet and Opus the difference is small (22 and 25, sign test p = 0.45) and the price is not.
- **The complaints of the larger ones are worth reading,** see below.
- **Keep the linter.** One commit used a function that was never imported. All ten reviews missed it. `ruff`, `mypy`, `pyright` and tests the project already had all see it. That is not a contest: `ruff` and `mypy` catch only this one bug of the 68, `pyright` one more.

The bugs are hard on purpose. Each had been merged, past whatever review and tests the project has, so tests and linters have little left to find here by construction. These numbers say nothing about how many bugs your reviewer stops on an ordinary day.

## Were the complaints about the fixes right?

A complaint about a commit that repairs a bug looks like a false alarm. So every one of them was tried: a small script, on the commit before the fix and on the fix, and for the hosted models also on the newest version.

| | fixes they complained about | a complaint was a real bug | true, but harmless or not new | wrong |
|---|--:|--:|--:|--:|
| Claude Opus 5.6 | 8 | **6** | 1 | 1 |
| Opus, second run | 7 | **5** | 1 | 1 |
| Claude Sonnet 5.6 | 8 | **4** | 1 | 3 |
| Sonnet, second run | 6 | **4** | 1 | 1 |
| Claude Haiku 5.5 | 5 | **1** | 3 | 1 |
| the five small ones | 41 | **2** | 13 | 26 |

Counted per fix, by the best complaint about it. The six fixes with a real bug are the same ones in every row of the hosted models. In five of the six, at least one of these bugs was still in the newest version on 30 December 2026. A typical wrong one: "`last_names` may not be defined". It is defined, in a file that is not part of the diff.

So a complaint of the largest reviewer about a fix was worth running. One of a small reviewer mostly was not. All of them with their results: [hosted](study_2_checks/data/complaints_tried.csv), [small](study_2_checks/data/complaints_small.csv). "Real" means that the script shows it. It is the judgement of this study, not of the projects.

## The same question on another data set

[Study 1](study_1_overlap) uses data that others published: 51 wrong patches for Django, each read by 11 AI reviewers. Averaged over all groups of five, 9.4% of the wrong patches pass all five reviewers. If their mistakes had nothing to do with each other it would be 0.7%, so about 13 times fewer. The second reviewer helps, the fifth hardly does. On the 68 bugs above this effect is much smaller (85% missed by all five against 70%), because the small reviewers catch so little to begin with. The authors of that data warn that in 26 of the 51 wrong patches the failing test checks something the issue may not ask for, and several of the 11 reviewers come from the same model family.

## Try it on your own project

```
python your_pipeline.py find --repo ~/code/app --out bugs.json
python your_pipeline.py run  --repo ~/code/app --bugs bugs.json --checks checks.json
```

The first command looks for bug fixes in your history and the commit that brought each bug. The second runs your checks on both and shows what each one catches, what only it catches and how often it complains about a fix. An AI reviewer is one more shell command in `checks.json`. Python 3.9 or newer, no packages. It runs your checks, so use it only on code you trust.

## Limits

- 68 bugs, 35 Python projects. The 95% range for the first run of Opus is 25 to 50%, for "missed by all five small ones" 77 to 93%.
- The reviewers saw title, diff and 12 lines around each change, not the repository. A reviewer that can open files and run tests may do better: with the repository at hand, the best agent in CRBugBench (below) finds 64% of such bugs.
- All three hosted models come from one company. I did not test a second large model from another one.
- The small models ran in llama.cpp, one patch per request, 4-bit files, with a thinking limit of 4,000 tokens. Three of the five small ones reached it in most of their reviews, and gpt-oss-20b needed a second try with less thinking in 43 of 136. Devstral complained once in 136 reviews, so it hardly counts as a fifth reviewer. The Claude models ran in Claude Code, 17 patches in one go, never both patches of a bug together. So the tables compare setups you could run, not models under equal conditions.
- Whether a complaint names the real bug was read one by one with a Claude model, not by a second person. That is a Claude model judging Claude models among others. In the first run it saw the model names, in the second run it did not. A second pass by another Claude model changed four labels of the first run. With all doubtful labels counted as no, then as yes: the five small ones catch 8 to 13, Opus 24 to 28, all ten reviews 30 to 38. All complaints and labels are in [same_bug.csv](study_2_checks/data/same_bug.csv) and [second_run_same_bug.csv](study_2_checks/data/second_run_same_bug.csv).
- The Claude models may have seen some of these projects after the fix. In the second run one of the 16 agents reported a vague memory of two later versions, another of two more. Of the 40 bugs fixed since 1 November 2026 Opus caught 13 in the first run, of the 28 older ones 12.
- In five of the 68 cases one can argue whether it is a bug at all. They are marked in [bugs.csv](study_2_checks/data/bugs.csv).
- The cost is an estimate from the token counts at the list prices of 30 December 2026, and includes the overhead of Claude Code.

## Known before

- CRBugBench, October 2026 ([arXiv 2610.13668](https://arxiv.org/abs/2610.13668), Microsoft and Carnegie Mellon University): 1,000 review tasks from 98 open-source repositories in five languages, half of them bugs found after the merge, with the repository at hand. It is larger than this study. The best agent finds 64% of the bugs found after the merge, and pooling three or five runs of one model adds about 5 points for about four to six times the price. It counts the bugs that are found. What is added here is the other side: the later fix as a hidden control, and every complaint about it tried.
- Bismuth, AI Engineer World's Fair 2025 ([talk](https://ai.engineer/talks/agents-reported-thousands-of-bugs-how-many-were-real-ian-butler-and-nick-gregory)): 100 bugs from more than 84 repositories, all already repaired, given to coding agents that search a whole project. The best one found 10, and most reports were false.
- Stone, July 2026 ([zenodo.21328807](https://doi.org/10.5281/zenodo.21328807)): 15 model versions on 33 pieces of work of one team, 294 confirmed issues. 57% of the issues were found by only one model, so several models find more than one.
- Quickchat, November 2026 ([post](https://quickchat.ai/post/same-code-reviewer-three-models-three-different-reviewers)): the same reviewer with three models on 185 pull requests of a benchmark. They catch 84 to 89% of 520 bugs. That answer key was built by AI agents, so it holds bugs that an AI can see. The 68 bugs here come from what later broke.
- [arXiv 2611.33639](https://arxiv.org/abs/2611.33639), November 2026: 1,800 reviews of 90 Django patches. More effort helps only up to a point, and no setting was a reliable gate. Study 1 uses its data.

How the bugs were found and all tables: [study_2_checks](study_2_checks). Code: MIT. Data of study 1: MIT, see [its licence](study_1_overlap/DATA_LICENSE).
