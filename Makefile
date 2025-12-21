# Moni Makefile
# Common commands for database setup, data import, and development

.PHONY: help install setup migrate seed import-categorize import-transactions truncate-db run-dev run-frontend run-backend test clean package-backend package-frontend package-full publish publish-test build-exe build-exe-clean install-exe uninstall-exe

# Colors for output
GREEN = \033[0;32m
YELLOW = \033[1;33m
BLUE = \033[0;34m
RED = \033[0;31m
NC = \033[0m # No Color

# Help target
help:
	@echo "$(BLUE)Moni Makefile - Common Commands:$(NC)"
	@echo ""
	@echo "$(GREEN)Setup & Installation:$(NC)"
	@echo "  make install       - Install Python and Node.js dependencies"
	@echo "  make setup         - Full setup: install deps, migrate DB, install frontend"
	@echo "  make migrate       - Run database migrations"
	@echo ""
	@echo "$(GREEN)Data Import & Management (Developer):$(NC)"
	@echo "  make import-transactions - Import transactions from transactions.json"
	@echo "  make import-categorize   - Categorize uncategorized transactions using AI"
	@echo "  make truncate-db         - Clear all database tables (DANGEROUS)"
	@echo "  make seed                - Import + categorize transactions (full workflow)"
	@echo ""
	@echo "$(GREEN)Development:$(NC)"
	@echo "  make run-dev       - Run both backend and frontend (requires 2 terminals)"
	@echo "  make run-backend   - Run FastAPI backend server"
	@echo "  make run-frontend  - Run Vue.js frontend dev server"
	@echo "  make cli-serve     - Start server via CLI (recommended)"
	@echo ""
	@echo "$(GREEN)CLI Commands (User-facing):$(NC)"
	@echo "  moni init           - Initialize user directory (~/.moni)"
	@echo "  moni serve          - Start server with backend + frontend"
	@echo "  moni info           - Show application info"
	@echo ""
	@echo "$(GREEN)Make CLI shortcuts:$(NC)"
	@echo "  make cli-init            - Initialize user directory"
	@echo "  make cli-info            - Show app info"
	@echo "  make cli-serve           - Start development server"
	@echo "  make cli-help            - Show CLI help"
	@echo "  make cli-test            - Test CLI installation"
	@echo ""
	@echo "$(GREEN)User Directory Structure:$(NC)"
	@echo "  ~/.moni/"
	@echo "  ├── config/              - Configuration files"
	@echo "  ├── data/                - Database files"
	@echo "  └── logs/                - Application logs"
	@echo ""
	@echo "$(GREEN)Utilities:$(NC)"
	@echo "  make test          - Run tests (if any)"
	@echo "  make clean         - Clean Python cache files"
	@echo ""
	@echo "$(GREEN)Packaging & Publishing:$(NC)"
	@echo "  make build            - Build Python package (wheel + sdist)"
	@echo "  make publish-test     - Publish to TestPyPI"
	@echo "  make publish          - Publish to PyPI"
	@echo "  make package-frontend - Create frontend bundle"
	@echo "  make package-full     - Create full deployment package"
	@echo ""
	@echo "$(GREEN)Standalone Executable:$(NC)"
	@echo "  make build-exe        - Build standalone executable (macOS/Linux)"
	@echo "  make install-exe      - Build + install to ~/.local/bin"
	@echo "  make uninstall-exe    - Remove from ~/.local/bin"
	@echo "  make build-release    - Build exe + create release archive"
	@echo ""
	@echo "$(GREEN)Other:$(NC)"
	@echo "  make help          - Show this help message"
	@echo ""

# Installation
install:
	@echo "$(YELLOW)Installing Python dependencies...$(NC)"
	uv sync
	@echo "$(YELLOW)Installing Node.js dependencies...$(NC)"
	npm install
	@echo "$(GREEN)Package installed! You can now use: moni --help$(NC)"

# Setup
setup: install migrate
	@echo "$(GREEN)Setup complete!$(NC)"

# Database migrations
migrate:
	@echo "$(YELLOW)Running database migrations...$(NC)"
	alembic upgrade head


truncate-db:
	@echo "$(RED)WARNING: This will delete ALL data from the database!$(NC)"
	@echo "Tables to be cleared:"
	@echo "  - transactions"
	@echo "  - uploaded_files"
	@echo "  - asset_values"
	@echo "  - asset_categories"
	@echo "  - asset_subcategories"
	@read -p "Are you sure? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		echo "$(YELLOW)Truncating database...$(NC)"; \
		python truncate_db.py; \
		echo "$(GREEN)Database truncated successfully!$(NC)"; \
	else \
		echo "$(YELLOW)Operation cancelled.$(NC)"; \
	fi

# Development servers
run-backend:
	@echo "$(YELLOW)Starting FastAPI backend server...$(NC)"
	@echo "Backend will be available at: http://localhost:8000"
	@echo "API docs at: http://localhost:8000/docs"
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

cli-serve:
	@echo "$(YELLOW)Starting Moni server via CLI...$(NC)"
	@echo "This will start both backend and serve frontend (if built)"
	@echo "For development with auto-reload: moni serve --reload"
	@echo "For production: moni serve"
	@echo ""
	@echo "Note: Make sure the package is installed first: make install"
	moni serve --reload

cli-info:
	@echo "$(YELLOW)Application Information...$(NC)"
	moni info

cli-db-migrate:
	@echo "$(YELLOW)Running database migrations...$(NC)"
	moni db migrate

cli-import:
	@echo "$(YELLOW)Importing transactions...$(NC)"
	moni import

cli-init:
	@echo "$(YELLOW)Initializing Moni user directory...$(NC)"
	moni init

cli-help:
	@echo "$(BLUE)Moni CLI Help$(NC)"
	@echo ""
	moni --help
	@echo ""
	@echo "$(YELLOW)For specific command help:$(NC)"
	@echo "  moni init --help"
	@echo "  moni serve --help"
	@echo "  moni info --help"

cli-test:
	@echo "$(YELLOW)Testing CLI installation...$(NC)"
	@echo ""
	@echo "1. Testing help command:"
	moni --help
	@echo ""
	@echo "2. Testing init command:"
	moni init
	@echo ""
	@echo "3. Testing info command:"
	moni info
	@echo ""
	@echo "$(GREEN)CLI is working correctly!$(NC)"

run-frontend:
	@echo "$(YELLOW)Starting Vue.js frontend dev server...$(NC)"
	@echo "Frontend will be available at: http://localhost:5173"
	cd app/static && npm run dev

run-dev:
	@echo "$(BLUE)Development Setup:$(NC)"
	@echo "Option 1 (Recommended):"
	@echo "  Run: moni serve --reload"
	@echo "  This starts backend + serves frontend (if built)"
	@echo ""
	@echo "Option 2 (Separate processes):"
	@echo "  Terminal 1: make run-backend"
	@echo "  Terminal 2: make run-frontend"
	@echo ""
	@echo "URLs:"
	@echo "  Backend: http://localhost:8000"
	@echo "  Frontend: http://localhost:5173 (dev) or http://localhost:8000 (built)"
	@echo "  API Docs: http://localhost:8000/docs"


clean:
	@echo "$(YELLOW)Cleaning build artifacts...$(NC)"
	rm -rf dist/ build/ *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name "*.pyd" -delete 2>/dev/null || true
	@echo "$(GREEN)Cleaned!$(NC)"

# Build Python package
build: clean
	@echo "$(YELLOW)Building Python package...$(NC)"
	uv run python -m build
	@echo "$(GREEN)Build complete!$(NC)"
	@echo ""
	@ls -la dist/
	@echo ""
	@echo "$(YELLOW)Verifying package...$(NC)"
	uv run twine check dist/*

# Publish to TestPyPI (for testing)
publish-test: build
	@echo "$(YELLOW)Publishing to TestPyPI...$(NC)"
	@echo "$(BLUE)Username: __token__$(NC)"
	@echo "$(BLUE)Password: Your TestPyPI API token$(NC)"
	@echo ""
	uv run twine upload --repository testpypi dist/*
	@echo ""
	@echo "$(GREEN)Published to TestPyPI!$(NC)"
	@echo ""
	@echo "$(YELLOW)To test install:$(NC)"
	@echo "  pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ moni"

# Publish to PyPI (production)
publish: build
	@echo "$(RED)Publishing to PyPI (PRODUCTION)...$(NC)"
	@echo "$(BLUE)Username: __token__$(NC)"
	@echo "$(BLUE)Password: Your PyPI API token$(NC)"
	@echo ""
	@read -p "Are you sure you want to publish to PyPI? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		uv run twine upload dist/*; \
		echo ""; \
		echo "$(GREEN)Published to PyPI!$(NC)"; \
		echo ""; \
		echo "$(YELLOW)To install:$(NC)"; \
		echo "  pip install moni"; \
	else \
		echo "$(YELLOW)Publish cancelled.$(NC)"; \
	fi

# Build standalone executable
build-exe: build-exe-clean
	@echo "$(YELLOW)Building standalone executable...$(NC)"
	@echo "Step 1: Installing PyInstaller..."
	uv sync --extra exe
	@echo ""
	@echo "Step 2: Building frontend (if not already built)..."
	@if [ ! -d "app/static/dist" ]; then \
		echo "Building Vue.js frontend..."; \
		cd app/static && npm run build; \
	else \
		echo "Frontend already built, skipping..."; \
	fi
	@echo ""
	@echo "Step 3: Running PyInstaller..."
	uv run pyinstaller moni.spec --clean
	@echo ""
	@echo "$(GREEN)Build complete!$(NC)"
	@echo ""
	@echo "Executable location: dist/moni"
	@echo "Size: $$(du -h dist/moni 2>/dev/null | cut -f1 || echo 'N/A')"
	@echo ""
	@echo "$(YELLOW)To test:$(NC)"
	@echo "  ./dist/moni --version"
	@echo "  ./dist/moni --help"
	@echo "  ./dist/moni init"
	@echo "  ./dist/moni serve"

build-exe-clean:
	@echo "$(YELLOW)Cleaning PyInstaller artifacts...$(NC)"
	@rm -rf build/ dist/moni dist/moni.app 2>/dev/null || true
	@rm -rf *.spec.bak 2>/dev/null || true

# Create release archives for distribution
build-release: build-exe
	@echo "$(YELLOW)Creating release archive...$(NC)"
	@PLATFORM=$$(uname -s | tr '[:upper:]' '[:lower:]'); \
	ARCH=$$(uname -m); \
	VERSION=$$(grep 'version = ' pyproject.toml | head -1 | cut -d'"' -f2); \
	ARCHIVE_NAME="moni-$${VERSION}-$${PLATFORM}-$${ARCH}"; \
	mkdir -p releases; \
	if [ "$${PLATFORM}" = "darwin" ]; then \
		zip -j "releases/$${ARCHIVE_NAME}.zip" dist/moni; \
	else \
		tar -czvf "releases/$${ARCHIVE_NAME}.tar.gz" -C dist moni; \
	fi; \
	echo ""; \
	echo "$(GREEN)Release archive created:$(NC)"; \
	ls -la releases/

# Install executable to user PATH
install-exe: build-exe
	@echo "$(YELLOW)Installing moni to ~/.local/bin...$(NC)"
	@mkdir -p ~/.local/bin
	@cp dist/moni ~/.local/bin/moni
	@chmod +x ~/.local/bin/moni
	@echo "$(GREEN)Installed successfully!$(NC)"
	@echo ""
	@if echo "$$PATH" | grep -q "$$HOME/.local/bin"; then \
		echo "$(GREEN)~/.local/bin is in your PATH$(NC)"; \
		echo ""; \
		echo "You can now run: moni --version"; \
	else \
		echo "$(YELLOW)WARNING: ~/.local/bin is not in your PATH$(NC)"; \
		echo ""; \
		echo "Add this to your shell profile (~/.bashrc, ~/.zshrc, etc.):"; \
		echo ""; \
		echo "  export PATH=\"\$$HOME/.local/bin:\$$PATH\""; \
		echo ""; \
		echo "Then restart your terminal or run: source ~/.zshrc"; \
	fi

# Uninstall executable
uninstall-exe:
	@echo "$(YELLOW)Uninstalling moni from ~/.local/bin...$(NC)"
	@rm -f ~/.local/bin/moni
	@echo "$(GREEN)Uninstalled successfully!$(NC)"

package-frontend:
	@echo "$(YELLOW)Creating frontend package...$(NC)"
	@mkdir -p dist/frontend
	@echo "Building frontend..."
	@cd app/static && npm run build
	@echo "Creating distributable archive..."
	@cd app/static && tar -czf ../../dist/frontend/moni-frontend.tar.gz dist/ package.json vite.config.ts tsconfig.json tailwind.config.js postcss.config.js 2>/dev/null || true
	@echo "$(GREEN)Frontend package created: dist/frontend/moni-frontend.tar.gz$(NC)"
	@echo "Size: $$(du -h dist/frontend/moni-frontend.tar.gz 2>/dev/null | cut -f1 || echo 'N/A')"
	@echo ""
	@echo "$(BLUE)To deploy:$(NC)"
	@echo "  tar -xzf dist/frontend/moni-frontend.tar.gz -C /path/to/deploy"

package-full:
	@echo "$(YELLOW)Creating full application package...$(NC)"
	@echo "Step 1: Building Python package..."
	uv run python -m build --wheel --outdir dist/
	@echo ""
	@echo "Step 2: Building frontend..."
	@cd app/static && npm run build
	@mkdir -p dist/full
	@echo ""
	@echo "Step 3: Creating deployment bundle..."
	@cp dist/*.whl dist/full/ 2>/dev/null || echo "No wheel found"
	@cp -r app/static/dist dist/full/frontend 2>/dev/null || true
	@cp -r migrations dist/full/
	@cp alembic.ini dist/full/
	@cp README.md dist/full/
	@cp Makefile dist/full/
	@echo ""
	@echo "Step 4: Creating deployment script..."
	@cat > dist/full/deploy.sh << 'EOF'
#!/bin/bash
set -e

echo "Moni Deployment Script"
echo "======================"

# Check if Python 3.11+ is available
if ! command -v python3 &> /dev/null; then
    echo "Python 3.11+ required. Please install it first."
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

# Install Python package
echo "Installing Python backend..."
pip install --upgrade pip
pip install *.whl

# Install frontend dependencies
echo "Setting up frontend..."
cd frontend
npm install --production

echo ""
echo "Deployment complete!"
echo ""
echo "To start the application:"
echo "  1. Activate venv: source .venv/bin/activate"
echo "  2. Initialize: moni init"
echo "  3. Setup DB: moni db"
echo "  4. Start server: moni serve"
echo ""
echo "Frontend is in ./frontend/dist/"
echo "Serve it with any static file server or configure FastAPI to serve it"
EOF
	@chmod +x dist/full/deploy.sh
	@echo ""
	@echo "$(GREEN)Full package created: dist/full/$(NC)"
	@echo "Contents:"
	@ls -la dist/full/
	@echo ""
	@echo "$(BLUE)Package structure:$(NC)"
	@echo "  dist/full/"
	@echo "  ├── *.whl (Python package)"
	@echo "  ├── frontend/ (Built Vue.js app)"
	@echo "  ├── migrations/ (Database migrations)"
	@echo "  ├── alembic.ini"
	@echo "  ├── README.md"
	@echo "  ├── Makefile"
	@echo "  └── deploy.sh (Automated deployment)"
	@echo ""
	@echo "$(YELLOW)To use:$(NC)"
	@echo "  cd dist/full && ./deploy.sh"

# Quick setup for new developers
quick-start:
	@echo "$(BLUE)Quick Start Guide:$(NC)"
	@echo ""
	@echo "For Users (Shipped App):"
	@echo "  $(YELLOW)moni init$(NC)            - Setup user directory (~/.moni)"
	@echo "  $(YELLOW)moni serve$(NC)           - Start the application"
	@echo "  $(YELLOW)moni info$(NC)            - Show system info"
	@echo ""
	@echo "For Developers:"
	@echo "  $(YELLOW)make setup$(NC)                - Full development setup"
	@echo "  $(YELLOW)make seed$(NC)                 - Import sample data"
	@echo "  $(YELLOW)make run-dev$(NC)              - Start dev servers"
	@echo ""
	@echo "Packaging & Publishing:"
	@echo "  make build                 - Build Python package"
	@echo "  make publish-test          - Upload to TestPyPI"
	@echo "  make publish               - Upload to PyPI"
	@echo "  make package-full          - Create distributable package"
