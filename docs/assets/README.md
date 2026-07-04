# Architecture assets

Export the diagram from [`docs/architecture/truthexpiry-architecture.mmd`](../architecture/truthexpiry-architecture.mmd).

Requires Node.js `npx` (not a Python project dependency).

```powershell
# SVG (primary vector export)
npx -y @mermaid-js/mermaid-cli `
  -i docs/architecture/truthexpiry-architecture.mmd `
  -o docs/assets/truthexpiry-architecture.svg `
  -b transparent

# 16:9 PNG for slides
npx -y @mermaid-js/mermaid-cli `
  -i docs/architecture/truthexpiry-architecture.mmd `
  -o docs/assets/truthexpiry-architecture-16x9.png `
  -b white `
  -w 1920 `
  -H 1080
```

After export, confirm subgraph labels are legible and the diagram does not show the LLM assigning validity labels. Re-run after any edit to the Mermaid source.

Generated files are optional for `pytest`; architecture accuracy is enforced by review and tests.
