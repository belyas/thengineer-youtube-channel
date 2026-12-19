# Thengineer: code from the videos

Every video on [Thengineer](https://www.youtube.com/@thengineer-tech) runs a real experiment on AI agents and reads its numbers from the output. This is that code, free to download and run. One folder per video, named after the video's title.

## Videos

<!-- videos:start -->
| Video | Code |
|---|---|
| How AI Agent Memory Actually Works (30 Lines of Python) | [how-ai-agent-memory-actually-works-30-lines-of-python/](how-ai-agent-memory-actually-works-30-lines-of-python/) |
| How MCP Servers Actually Work (18 Lines of Python) | [how-mcp-servers-actually-work-18-lines-of-python/](how-mcp-servers-actually-work-18-lines-of-python/) |
| How Subagents Actually Work (One Python Function) | [how-subagents-actually-work-one-python-function/](how-subagents-actually-work-one-python-function/) |
| My AI Agent Eval Said 10/10. Four Answers Were Wrong. | [my-ai-agent-eval-said-10-10-four-answers-were-wrong/](my-ai-agent-eval-said-10-10-four-answers-were-wrong/) |
<!-- videos:end -->

## Run one

```sh
git clone https://github.com/belyas/thengineer-youtube-channel.git
cd thengineer-youtube-channel/<folder>
pip install -r requirements.txt   # only if the folder has one
python3 run.py
```

Python 3.11+. No API key needed: when a video uses a model, the folder ships a local stub with scripted replies or hand-written fixtures, and its README says how to plug in a real one.

## What's in a folder

- `README.md`: the question, how the code works file by file, the results and what the run doesn't show. Start here.
- `run.py`: runs the whole experiment and rewrites `results.json`.
- `results.json`: every number the video uses comes from this file.
- `claims.json`: each number the video says, and where it sits in `results.json`. Rerun, then compare.
- `run.log`: raw output of the last run, when there is one.

Every folder is rerun from a clean copy before it's pushed, and the push is refused if `results.json` comes out different or a claim doesn't hold. Stubs and fixtures are labeled in the video and in the folder's README.

## Questions

Something doesn't run, or you get different numbers? Open an issue with the folder name and your output, or leave a comment under the video.
