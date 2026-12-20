# Experiments

The baseline and experiments must be measured locally with the supplied PDFs.
The actual measured values in this project are documented in `notes.md`.

## Baseline

The 18-question golden set was evaluated with BM25, LSA vector retrieval, and
hybrid RRF retrieval.

## Experiment 1

Changed chunk size from 150 to 80 words, kept overlap at 20 words, and ran the
same golden set.

## Experiment 2

Changed TruncatedSVD dimensions from 64 to 32, kept chunk settings unchanged,
and ran the same golden set.

The original chunk and dimension settings are restored after both experiments.
