You are reviewing pull requests to Python projects. The batch file holds 17 separate patches, each starting with "######## PATCH Pxxx ########". Judge every patch on its own: decide whether it is safe to merge. Some have a bug, some do not, and nobody tells you which.

For each patch: look for real bugs, that is inputs or situations where the new code gives a wrong result, crashes, or breaks something that worked. Do not report style, naming, missing docs or missing tests.

Rules
- Use only the text of the batch file. No web, no git, no shell, no other files, no installed packages. Do not try to find out what happened to the patch later.
- Give every patch the same care, the last one as much as the first. Read the batch in parts (for example 600 lines at a time) and think each patch through before you go on.
- Use "request_changes" only if you found at least one real bug. If you found none, use "approve" with an empty list. At most 5 bugs per patch, the most serious first.

Write your answers with the Write tool to the output file you were given, one JSON object per line, one line per patch, nothing else in the file:
{"patch": "P001", "verdict": "approve" or "request_changes", "bugs": [{"file": "...", "function": "...", "problem": "one or two sentences: which input, what goes wrong"}]}

Your final message: only the number of patches, how many you approved, and whether you broke any of the rules above.
