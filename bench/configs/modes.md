# Experiment Modes

This file documents the three policy modes exposed by `runner/execute.py`.

## baseline1 — Vanilla One-shot

- **Personas:** none (single model behavior)
- **Loop:** no iterative recovery loop
- **Flow:** probe failure -> one proposed fix -> verify once

```bash
python runner/execute.py --mode baseline1 --config bench/configs/tasks_v1.json --agent oracle
```

## baseline2 — Single-Agent Loop

- **Personas:** none (monolithic `single` persona)
- **Loop:** yes, up to `--max-steps`
- **Flow:** probe -> [verify -> propose -> execute]*

```bash
python runner/execute.py --mode baseline2 --config bench/configs/tasks_v1.json --agent oracle
```

## proposed — Multi-Persona Closed-Loop

- **Personas:** `analyst` -> `architect` -> `operator`
- **Loop:** yes, up to `--max-steps`
- **Flow:** probe -> [verify -> analyze -> plan -> execute]*

```bash
python runner/execute.py --mode proposed --config bench/configs/tasks_v1.json --agent oracle
```

## Agent Backends

| Backend | Description |
| --- | --- |
| `oracle` | Replays `fallback_commands` from task config (pipeline testing) |
| `llm` | Planned next: OpenAI / Ollama integration |

## Fairness Notes

- Use the same `--max-steps`, model, and task config across modes.
- Keep prompt templates in `runner/prompts.py` fixed-length where possible.
- Log labels default to mode name; override with `--name` if needed.
