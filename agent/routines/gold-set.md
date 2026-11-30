# Gold set and the writing loop

The gold set is `knowledge/voice/gold-set.json`: his ranking in his order (1 Whole Earth Theory ... 10 De-Financializing Social Tokens), the Trilemma unranked, Erdos excluded (he read it as GPT-aided), Our Utopia as a register counter-example. Hashes are pinned; `scripts/local/gold_set_check.py` validates them. No holdouts, per his 2026-11-30 decision (the old `holdout/` dir stays until a follow-up re-pins W08).

How it plugs into the existing loop (`scripts/local/writing.py`, no new loop):
- Ordered steps with saved, hash-pinned stage outputs: already enforced.
- Source fact-check hard gate: the facts step maps every number and long quote to a source span, and now `fact_gate.py` blocks any sentence that says the source is silent unless each named term is absent from that source text.
- Pattern check: `scripts/local/voice/pattern_flags.py FILE` prints flagged sentences. Advisory only; his own older pieces trip it.
- Judge in a fresh context, severity graded material/advisory: already enforced (a writer cannot review its own work).
- Round cap: `max_rounds` is 3, already enforced.

The loop stays off (`new_voice_writing_enabled` false) and executors are unconfigured.
