# api-cost-lens

Analyze API call logs from local CSV files and produce a compact summary of
usage, latency, error rate, and estimated cost.

This is intentionally vendor-neutral. It works well for quick experiments,
internal tools, and model/API evaluation notebooks that export CSV rows.

## CSV Format

Required columns:

- `timestamp`
- `provider`
- `model`
- `status_code`
- `latency_ms`
- `input_tokens`
- `output_tokens`
- `usd_cost`

See `examples/sample_calls.csv`.

## Usage

```bash
python -m api_cost_lens.analyze examples/sample_calls.csv
python -m api_cost_lens.analyze examples/sample_calls.csv --group-by model --json
```

Development:

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Roadmap

- Add hourly trend output
- Add Markdown report export
- Add budget threshold alerts

## License

MIT
