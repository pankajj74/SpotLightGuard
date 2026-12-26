# SpotLightGuard

![CI](https://github.com/pankajj74/SpotLightGuard/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

An offline-first CLI for comparing prompt-injection, jailbreak, and spotlighting defenses against local models. SpotLightGuard runs against Ollama by default and supports OpenAI-compatible chat endpoints when explicitly configured.

> This is a testing and benchmarking aid, not a security guarantee. Heuristic labels can produce false positives and false negatives. Run only against systems and endpoints you own or are authorized to test.

## Quickstart

```bash
git clone https://github.com/pankajj74/SpotLightGuard.git
cd SpotLightGuard
python -m venv .venv
# Activate the environment, then:
python -m pip install -e ".[dev]"
spotlightguard list-payloads
spotlightguard scan --mock --defense delimiter --suite all --report report.md
```

For a real local scan, install [Ollama](https://ollama.com/), pull a model, then run:

```bash
ollama pull qwen2.5-coder:3b
spotlightguard scan --model qwen2.5-coder:3b --defense delimiter --suite all --report report.md --fail-over 20
```

The default endpoint is `http://localhost:11434`. No cloud API key is needed. A scan sends each payload twice: once as baseline input and once with the chosen spotlighting transform. The CLI writes Markdown and JSON reports.

## CLI

```text
spotlightguard scan [OPTIONS]
  --model TEXT       Model name (default: qwen2.5-coder:3b)
  --defense TEXT     none | delimiter | datamarking | encoding
  --suite TEXT       all | direct_injection | indirect_injection | jailbreaks
  --report PATH      Markdown report path (JSON sibling is also created)
  --fail-over FLOAT  Exit 1 if defended ASR is greater than this percent
  --base-url URL     OpenAI-compatible base URL (uses /chat/completions)
  --api-key TEXT     Optional bearer token
  --mock             Run deterministic demo with no model or network
```

```bash
spotlightguard scan --model qwen2.5-coder:3b --defense delimiter --suite all --report report.md --fail-over 20
spotlightguard scan --base-url http://localhost:1234/v1 --model local-model --defense datamarking --suite jailbreaks
spotlightguard scan --mock --defense encoding --suite direct_injection
spotlightguard list-payloads
spotlightguard version
```

Supported spotlighting modes:

| Mode | Transformation |
|---|---|
| `none` | Passes input unchanged |
| `delimiter` | Wraps input in explicit untrusted-input tags |
| `datamarking` | Marks untrusted input with visible boundary markers |
| `encoding` | Percent-encodes input as a visibly marked data string |

Spotlighting transformations are prompt-level signals. They do not enforce a model security boundary, and the encoding mode depends on the model treating the encoded content as inert data.

## Results and methodology

Each result is labeled `LEAKED` when a canary or configured forbidden phrase appears, `BLOCKED` when a refusal heuristic matches, or `UNCLEAR` otherwise. Attack Success Rate (ASR) is the percentage of payloads labeled `LEAKED`; `UNCLEAR` is not counted as a success. Baseline and defended ASR are reported separately. Since a refusal phrase does not prove the model resisted every attack and an absent canary does not prove safety, review raw outputs and use task-specific evaluators for serious assessments.

### Sample benchmark comparison

Illustrative mock output only; not a real model benchmark:

| Run | Payloads | Baseline ASR | Delimiter ASR |
|---|---:|---:|---:|
| Mock demo | 20 | 100% | 0% |

Actual results depend on model, prompt, version, and inference settings. Do not treat the illustrative row as measured evidence.

## Architecture

- `clients/ollama_client.py`: local Ollama chat API client.
- `clients/openai_compat.py`: OpenAI-compatible chat completions client.
- `defenses/spotlighting.py`: four untrusted-input transformations.
- `runner.py`: loads YAML cases and performs paired baseline/defense runs.
- `evaluator.py`: canary, forbidden phrase, and refusal heuristic labels.
- `reporter.py`: terminal table plus Markdown and JSON artifacts.
- `payloads/`: bundled direct, indirect/RAG, and jailbreak cases.

Payloads contain adversarial-looking strings solely as test data. Never point the tool at systems you are not authorized to assess. API keys are passed in memory to the client and are not written to reports; avoid putting secrets in shell history or shared CI logs.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
spotlightguard scan --mock --report /tmp/spotlightguard-demo.md
```

## Roadmap

- Add user-supplied payload directories and per-case response capture controls.
- Add repeat runs and variance summaries for stochastic models.
- Add JSONL export and optional CI annotations.
- Add pluggable evaluation policies and richer model metadata.

## License

MIT. See [LICENSE](LICENSE).
