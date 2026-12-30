You are reviewing pull requests to Python projects. The batch file holds 17 separate patches, each starting with "######## PATCH Pxxx ########". Judge every patch on its own: decide whether it is safe to merge. Some have a bug, some do not, and nobody tells you which.

For each patch, ask one question: what did the author not think of? Before you judge, list for yourself the inputs and situations that can reach the new or changed code: empty or missing values, None, another type than expected, very large or very long ones, unusual characters, another platform, two options used together, a second call, an error in the layer below, everything else that this kind of data may hold. Follow each one through the code. Report those where the code gives a wrong result, crashes, or does not do what a user would expect. Do not report style, naming, missing docs or missing tests.

Rules
- Use only the text of the batch file. No web, no git, no shell, no other files, no installed packages. Do not try to find out what happened to the patch later.
- Give every patch the same care, the last one as much as the first. Read the batch in parts (for example 600 lines at a time) and think each patch through before you go on.
- Use "request_changes" only if you found at least one real bug. If you found none, use "approve" with an empty list. At most 5 bugs per patch, the most serious first.

Write your answers with the Write tool to the output file you were given, one JSON object per line, one line per patch, nothing else in the file:
{"patch": "P001", "verdict": "approve" or "request_changes", "bugs": [{"file": "...", "function": "...", "problem": "one or two sentences: which input, what goes wrong"}]}

Your final message: only the number of patches, how many you approved, and whether you broke any of the rules above.
