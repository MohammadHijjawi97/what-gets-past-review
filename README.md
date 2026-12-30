# What gets past review

Many teams now let an AI review every pull request. When something slips through, the easy answer is one more reviewer. This repository measures what that buys, on bugs that were really merged.

**Five small AI reviewers together caught 10 of 68 bugs. One large reviewer caught 25.**

A commit to SymPy, "Make rs_cos_sin 2.5x faster", also made `cos(0)` equal to 0 in that function:

```python
if not p:
    return R(0), R(0)     # cosine and sine of zero. The fix, 467 days later: R(1), R(0)
```

It came in with a pull request and the tests passed. The five small reviewers read it: two approved, three complained about something else. The two larger hosted models saw it at once.

## The test

68 bugs in 35 open-source Python projects, from isort to SQLAlchemy. Each one was merged between March 2024 and December 2026, and fixed between June and December 2026 with a test that proves it. Every reviewer read two patches per bug and was not told which is which: the first commit, which brought the bug, and the later fix. (The titles were visible, and every fix has a word like "fix" or "crash" in its title, against 31 of the 68 first commits. That may keep the complaints about fixes low.) A catch counts only when the reviewer describes the bug that was fixed later. "Something looks wrong here" is not enough.

| reviewer | bugs caught, of 68 | complaints about the 68 fixes | cost per patch |
|---|--:|--:|--:|
| Devstral Small 2 (24B) | 0 | 0 | own laptop |
| Nemotron 3 Nano (30B) | 4 | 33 | own laptop |
| Gemma 4 (26B) | 4 | 10 | own laptop |
| gpt-oss-20b | 7 | 13 | own laptop |
| Qwen3.6 (35B) | 8 | 9 | own laptop |
| **all five together** | **10** | **41** | |
| Claude Haiku 5.5 | 13 | 5 | $0.02 |
| Claude Sonnet 5.6 | 22 | 8 | $0.04 |
| **Claude Opus 5.6** | **25** | **8** | **$0.14** |
| the three Claude models together | 28 | 14 | $0.20 |
| all eight together | 30 | 46 | |

- **More small reviewers: few catches, many complaints.** Going from one to five raises the catches from 7% to 15%, and the complaints about the fixes from 19% to 60%.
- **A better reviewer beats more reviewers.** The large one catches 18 bugs that the five small ones miss, they catch 3 that it misses. Even the smallest hosted model catches about as many as the five together, 13 and 10, and complains about 5 fixes, not 41.
- **The complaints of the better reviewer are worth reading.** It complained about 8 fixes, and in 6 of them it had found a new real bug. The five small ones complained about 41, and in 2 of them there was one.
- **38 of the 68 bugs got past all eight.**
- **Keep the linter.** One commit used a function that was never imported. All eight AI reviewers missed it. `ruff`, `mypy`, `pyright` and tests the project already had all see it. That is not a contest: `ruff` and `mypy` catch only this one bug of the 68, `pyright` one more.

The bugs are hard on purpose. Each had been merged, past whatever review and tests the project has, so tests and linters have little left to find here by construction. These numbers say nothing about how many bugs your reviewer stops on an ordinary day.

## Were the complaints about the fixes right?

A complaint about a commit that repairs a bug looks like a false alarm. So every one of them was tried: a small script, on the commit before the fix and on the fix, and for the hosted models also on the newest version.

| | fixes they complained about | a complaint was a real bug | true, but harmless or not new | wrong |
|---|--:|--:|--:|--:|
| the five small reviewers | 41 | **2** | 13 | 26 |
| the three hosted reviewers | 14 | **6** | 3 | 5 |
| of these, Claude Opus 5.6 | 8 | **6** | 1 | 1 |

Counted per fix, by the best complaint about it. Four of the six bugs that the hosted reviewers found in the fixes were still in the newest version on 30 December 2026. A typical wrong one: "`last_names` may not be defined". It is defined, in a file that is not part of the diff.

So a complaint of the large reviewer about a fix was worth running. One of a small reviewer mostly was not. All of them with their results: [hosted](study_2_checks/data/complaints_tried.csv), [small](study_2_checks/data/complaints_small.csv). "Real" is the judgement of this study, not of the projects.

## The same question on another data set

[Study 1](study_1_overlap) uses data that others published: 51 wrong patches for Django, each read by 11 AI reviewers. Averaged over all groups of five, 9.4% of the wrong patches pass all five reviewers. If their mistakes had nothing to do with each other it would be 0.7%, so about 13 times fewer. The second reviewer helps, the fifth hardly does. On the 68 bugs above this effect is much smaller (85% missed by all five against 70%), because the small reviewers catch so little to begin with. The authors of that data warn that in 26 of the 51 wrong patches the failing test checks something the issue may not ask for, and several of the 11 reviewers come from the same model family.

## Try it on your own project

```
python your_pipeline.py find --repo ~/code/app --out bugs.json
python your_pipeline.py run  --repo ~/code/app --bugs bugs.json --checks checks.json
```

The first command looks for bug fixes in your history and the commit that brought each bug. The second runs your checks on both and shows what each one catches, what only it catches and how often it complains about a fix. An AI reviewer is one more shell command in `checks.json`. Python 3.9 or newer, no packages. It runs your checks, so use it only on code you trust.

## Limits

- 68 bugs, 35 Python projects. The 95% range for the large reviewer is 25 to 50%, for "missed by all five" 77 to 93%.
- The reviewers saw title, diff and 12 lines around each change, not the repository. A reviewer that can open files and run tests may do better.
- One run per reviewer. The small models ran in llama.cpp, one patch per request, 4-bit files, with a thinking limit of 4,000 tokens. Three of the five reached it in most of their reviews, and gpt-oss-20b needed a second try with less thinking in 43 of 136. Devstral complained once in 136 reviews, so it hardly counts as a fifth reviewer. The Claude models ran in Claude Code, 17 patches in one go, never both patches of a bug together. So the table compares setups you could run, not models under equal conditions.
- Whether a complaint names the real bug was read one by one with a Claude model that saw the model names, not by a second person. That is a Claude model judging Claude models among others. A second pass by another Claude model changed four labels. With all doubtful labels counted as no, then as yes: the five small ones catch 8 to 13, the large one 24 to 28, and 40 to 33 bugs get past all eight. All complaints and labels are in [same_bug.csv](study_2_checks/data/same_bug.csv).
- The Claude models may have seen some of these projects after the fix. Of the 40 bugs fixed since 1 November 2026 the large one caught 13, of the 28 older ones 12.
- In five of the 68 cases one can argue whether it is a bug at all. They are marked in [bugs.csv](study_2_checks/data/bugs.csv).
- The cost is an estimate from the token counts at the list prices of 30 December 2026, and includes the overhead of Claude Code.

## Known before

- Stone, July 2026 ([zenodo.21328807](https://doi.org/10.5281/zenodo.21328807)): 15 model versions on 33 pieces of work of one team, 294 confirmed issues. 57% of the issues were found by only one model, so several models find more than one. That is true here too, but a better model found more than five extra ones.
- Quickchat, November 2026 ([post](https://quickchat.ai/post/same-code-reviewer-three-models-three-different-reviewers)): the same reviewer with three models on 185 pull requests of a benchmark. They catch 84 to 89% of 520 bugs. That answer key was built by AI agents, so it holds bugs that an AI can see. The 68 bugs here come from what later broke.
- [arXiv 2611.33639](https://arxiv.org/abs/2611.33639), November 2026: 1,800 reviews of 90 Django patches. More effort helps only up to a point, and no setting was a reliable gate. Study 1 uses its data.

I found no earlier test on merged bugs of many projects with the later fix as a control, and none that tried the complaints about the fixes.

How the bugs were found and all tables: [study_2_checks](study_2_checks). Code: MIT. Data of study 1: MIT, see [its licence](study_1_overlap/DATA_LICENSE).
