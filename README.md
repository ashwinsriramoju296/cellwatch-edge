# cellwatch-edge

Two small modules that a battery-cell plant needs before it puts a network on
its test-line hardware.

- `budget.py` answers one question: does this network fit the part we already
  ship? It returns SRAM need, weight bytes, compute time, memory time and which
  one binds.
- `triage.py` turns per-cell summaries into one band and one action for the
  line: premium, standard, watch, reject.

Every arithmetic step is closed form. No benchmark number is invented: the
hardware constants and the reachable share of peak are passed in and printed
back with the answer, so a wrong constant shows in the output.

## Run

```
PYTHONPATH=. python3 -m unittest discover -s tests -t . -v
PYTHONPATH=. python3 demo.py
```

18 tests pass on Python 3.11.

## Data reference

`data/README.md` names the public dataset whose feature meaning and value range
the code refers to. The code does not ship that data and does not claim any
number from it. All thresholds in `triage.py` are labelled line assumptions in
`LineAssumptions.source`.

## Licence

MIT.
