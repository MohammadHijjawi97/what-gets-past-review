# Study 1: five AI reviewers in a row

Run `python overlap.py .`

51 wrong patches from 45 Django issues, each read by 11 AI reviewers.

- Averaged over all 462 sets of five reviewers, 9.4% of the wrong patches pass all five (95% range 4.0 to 15.5). If their misses were independent it would be 0.7%. That is 13.2 times more (95% range 6.0 to 29.4, resampling issues).
- Two reviewers: 23.1% against 14.8%, 1.6 times more (1.3 to 1.9).
- Any five reviewers raise at least one false alarm on 51% of the 39 correct patches.
- Two reviews of wrong patches had no verdict and count as misses. Counting them as catches gives 13.9 instead of 13.2.

Limits: one project, and 9% of 51 is about five patches.

## Where the data comes from

`labels.csv` is the file of the same name, and `cross.csv` is `papers/cr-effort/cross-family/data/reviews.csv`, both unchanged from https://github.com/trustmybot/research-artifacts, released with "More Effort or a Different Model?" (arXiv 2611.33639) under the MIT licence, Copyright (c) 2026 Trust My Bot. The licence text is in [DATA_LICENSE](DATA_LICENSE). The overlap calculation is mine.
