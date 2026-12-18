# Case Study 135: Heavy-Hitter Detection in Data Streams

Needs Python 3.9+ (tested on 3.13). Run every command from this folder.
Use `python3` on Mac/Linux if `python` is not found.

## Run
    python src/main.py tests/data/hand_example.txt --k 3
    python src/main.py tests/data/hand_example.txt --k 3 --method exact
    python src/main.py tests/data/hand_example.txt --k 3 --method candidates
    python -m unittest discover -s tests -v

## Benchmarks (optional; results are already included)
    python benchmarks/run_benchmarks.py --quick   # short check, writes results_quick/
    python benchmarks/run_benchmarks.py           # full run, OVERWRITES results/ (about 2 min on test machine)
    pip install -r requirements.txt
    python benchmarks/make_graphs.py

If you re-run the full benchmark, timings change; the report and slides keep the old numbers.

## Regenerate test data
    python tests/make_data.py

## Folders
- src/                 algorithms and command line
- tests/               tests, inputs (data/*.txt), expected outputs (*.expected)
- benchmarks/          scripts; results/ has raw CSV, summary CSV, graphs, environment
- docs/                design document, report, presentation (editable + PDF), test evidence
- EXPLANATION_HINDI.md explanation and viva questions
