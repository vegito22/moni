# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2025-01-11

### Added
- Initial release of Moni
- CLI tool with `init`, `serve`, `db`, and `info` commands
- FastAPI backend with REST API
- Vue 3 frontend with TypeScript
- AI-powered transaction categorization (OpenAI/Ollama)
- Bank statement import (BOA, Discover, Citibank, Chase, Amex, Capital One)
- Asset management with hierarchical categories
- Analytics dashboard with charts
- Dark mode support
- SQLite database with Alembic migrations
- PyPI package distribution

### Features
- **Transaction Management**: Create, list, and categorize transactions
- **AI Assistant**: Chat interface for financial queries
- **Analytics**: 12-month expense tracking with visual charts
- **Asset Tracking**: Hierarchical category management
- **Bank Import**: CSV parsing for 6 major banks
- **User Profiles**: Configurable user preferences

### Technical
- Python 3.11+ support
- FastAPI with async support
- SQLModel ORM (SQLAlchemy + Pydantic)
- Click-based CLI with Rich formatting
- Vue 3 Composition API with Pinia state management
- Tailwind CSS with dark mode
- Chart.js for data visualization

[Unreleased]: https://github.com/vigneshaigal/moni/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/vigneshaigal/moni/releases/tag/v0.1.0
