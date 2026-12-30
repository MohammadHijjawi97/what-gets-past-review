#!/bin/bash
# reviews of the current bug list by one model, then again for whatever was added meanwhile
cd /lab; mkdir -p out; for i in 1 2; do python /code/review.py bugs.json out/$1.jsonl $1 http://aie-llm:8080 $2; done
