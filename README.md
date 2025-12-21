# Moni

AI-powered personal finance tracking with automatic transaction categorization.

[![PyPI version](https://badge.fury.io/py/moni.svg)](https://badge.fury.io/py/moni)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- **AI-Powered Categorization**: Automatic transaction categorization using OpenAI or Ollama
- **Analytics Dashboard**: Visual expense tracking with charts and trends
- **Asset Management**: Track assets with hierarchical categories
- **Bank Statement Import**: Support for BOA, Discover, Citibank, Chase, Amex, Capital One
- **Modern UI**: Vue 3 SPA with dark mode support
- **CLI Interface**: Easy-to-use command line tool

## Installation

### From PyPI (Recommended)

```bash
pip install moni
```

### From Source

```bash
git clone https://github.com/vigneshaigal/moni.git
cd moni
uv sync          # Python dependencies
npm install      # Frontend dependencies (optional)
```

## Quick Start

```bash
# Initialize user directory
moni init

# Setup database
moni db

# Start the server
moni serve
```

Then open http://localhost:8000 in your browser.

## CLI Commands

| Command | Description |
|---------|-------------|
| `moni --version` | Show version |
| `moni --help` | Show help |
| `moni init` | Initialize user directory (`~/.moni/`) |
| `moni db` | Setup database tables |
| `moni serve` | Start the server |
| `moni serve --reload` | Start with auto-reload (development) |
| `moni info` | Show application info |

### CLI Options

```bash
# Server options
moni serve --host 0.0.0.0 --port 8000
moni serve --reload --log-level debug
moni serve --config /path/to/config.toml

# Initialize options
moni init --force  # Re-initialize existing directory
```

## User Directory

After running `moni init`, the following structure is created:

```
~/.moni/
├── config/
│   └── moni.toml     # Configuration file
├── data/
│   └── moni.db       # SQLite database
├── logs/             # Application logs
└── README.md
```

## Configuration

Edit `~/.moni/config/moni.toml` to customize settings:

```toml
[app]
name = "Moni"
version = "0.1.0"
debug = false

[database]
url = "sqlite:///~/.moni/data/moni.db"

[server]
host = "0.0.0.0"
port = 8000

[logging]
level = "INFO"

[ai]
# OpenAI (default)
# Set OPENAI_API_KEY environment variable

# Or use Ollama
# provider = "ollama"
# model = "gemma3:1b"
# base_url = "http://localhost:11434/v1"
```

## Tech Stack

### Backend
- **FastAPI** - Python web framework
- **SQLModel** - Database ORM (SQLAlchemy + Pydantic)
- **Alembic** - Database migrations
- **Click** - CLI framework
- **Rich** - Terminal formatting

### Frontend
- **Vue 3** - Composition API
- **TypeScript** - Type safety
- **Pinia** - State management
- **Tailwind CSS** - Styling
- **Chart.js** - Visualizations
- **Vite** - Build tool

### AI
- **OpenAI** - GPT models for categorization
- **Ollama** - Local LLM support

## Development

### Setup

```bash
# Clone and install
git clone https://github.com/vigneshaigal/moni.git
cd moni
make install

# Or manually
uv sync
npm install
```

### Running in Development

```bash
# Option 1: Use CLI (recommended)
moni serve --reload

# Option 2: Separate processes
# Terminal 1: Backend
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd app/static && npm run dev
```

### Database Migrations

```bash
# Apply migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Rollback
alembic downgrade -1
```

### Building Frontend

```bash
npm run build:css    # Compile Tailwind
npm run build        # Build Vue app
```

## Project Structure

```
moni/
├── app/
│   ├── __init__.py          # Package version
│   ├── cli.py               # CLI entry point
│   ├── main.py              # FastAPI application
│   ├── models.py            # Database models
│   ├── dependencies.py      # Dependency injection
│   ├── config/              # Configuration
│   ├── endpoints/           # API routes
│   ├── repository/          # Data access layer
│   ├── services/            # Business logic
│   │   └── agent/           # AI assistant
│   └── static/              # Frontend (Vue.js)
├── migrations/              # Alembic migrations
├── pyproject.toml           # Python package config
├── LICENSE                  # MIT License
├── README.md                # This file
├── PUBLISHING.md            # PyPI publishing guide
└── Makefile                 # Development commands
```

## API Endpoints

All endpoints are under `/api/v1`:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/transactions` | List transactions |
| POST | `/transactions` | Create transaction |
| GET | `/analytics` | Get analytics data |
| POST | `/statements/upload` | Upload bank CSV |
| GET | `/asset_categories` | List asset categories |
| POST | `/asset_categories` | Create category |
| GET | `/profiles/me` | Get current profile |
| POST | `/assistant` | Chat with AI |

API documentation: http://localhost:8000/docs

## Make Commands

```bash
make help           # Show all commands
make install        # Install dependencies
make setup          # Full setup
make build          # Build Python package
make publish-test   # Publish to TestPyPI
make publish        # Publish to PyPI
make clean          # Clean build artifacts
```

## Publishing to PyPI

See [PUBLISHING.md](PUBLISHING.md) for detailed instructions.

Quick publish:

```bash
# Build and verify
make build

# Test on TestPyPI first
make publish-test

# Publish to PyPI
make publish
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

Vignesh Aigal

## Links

- **PyPI**: https://pypi.org/project/moni/
- **Repository**: https://github.com/vigneshaigal/moni
- **Issues**: https://github.com/vigneshaigal/moni/issues
