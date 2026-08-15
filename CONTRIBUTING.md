# Add a Turing 6000 row

A useful row is a measurement on **this card class**, not a model card copy.

1. Run on a Quadro RTX 6000 (Turing SM75, 24 GB). Name the GPU string from `llama-bench`.
2. Use the [METHOD](METHOD.md) command shape. Save the JSON (`-o json`).
3. Open a PR that adds:
   - `results/<model>/` raw JSON or markdown
   - one README table row with file size, tg128, pp512, commit, date
4. Keep Ada / Spark / Blackwell in a footnote or a different repo.

Do not overwrite another family's numbers. Do not commit GGUF weights.
