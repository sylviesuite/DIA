# DIA Web UI

Browser-based demo interface for the Defensive Instrumentation Assistant.

## Features

- 🌐 Try DIA without installing anything
- 📝 Paste Python code and see defensive checks generated
- 🔍 Side-by-side diff view
- 💾 Download modified code
- 📋 Copy to clipboard

## Development

### Install dependencies

```bash
pnpm install
```

### Run development server

```bash
pnpm dev
```

Visit `http://localhost:5173`

### Build for production

```bash
pnpm build
```

### Preview production build

```bash
pnpm preview
```

## Tech Stack

- **React** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **diff2html** - Diff visualization

## Mock Generator

The web UI uses a mock generator instead of calling the actual LLM API. This is because:

1. Browser security - can't safely store API keys in the browser
2. Demo purposes - shows the concept without requiring API access
3. Instant feedback - no API latency

For real LLM-powered instrumentation, use the CLI tool.

## Deployment

The UI can be deployed to:

- GitHub Pages
- Vercel
- Netlify
- Any static hosting service

Simply build the project and deploy the `dist/` folder.

## License

MIT
