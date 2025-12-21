import argparse
import os
import sys
import tomllib
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.endpoints.api.v1 import router as api_router

APP_NAME = "Moni"


def load_config_from_toml(config_path: str | None = None) -> dict[str, Any]:
    """
    Load configuration from a TOML file and merge with default settings.
    
    Args:
        config_path: Path to the TOML config file. If None, tries to load from
                    ./config.toml or uses defaults.
    
    Returns:
        Dictionary with merged configuration
    """
    config_data = {}
    
    # Try to load from specified path or default locations
    if config_path:
        config_file = Path(config_path)
        if not config_file.exists():
            print(f"⚠️  Config file not found: {config_path}")
            return config_data
    else:
        # Try default locations
        default_locations = [
            Path("./config.toml"),
            Path(__file__).parent.parent / "config.toml",
            Path.home() / ".moni" / "config" / "moni.toml"
        ]
        
        config_file = None
        for location in default_locations:
            if location.exists():
                config_file = location
                break
        
        if not config_file:
            # No config file found, return empty dict (will use defaults)
            return config_data
    
    try:
        with open(config_file, 'rb') as f:
            config_data = tomllib.load(f)
        print(f"✅ Loaded configuration from: {config_file}")
    except Exception as e:
        print(f"⚠️  Could not load config file: {e}")
    
    return config_data


def create_app(config_path: str | None = None) -> FastAPI:
    """
    Create FastAPI application with optional configuration file.
    
    Args:
        config_path: Path to TOML config file
    
    Returns:
        FastAPI application instance
    """
    # Load configuration from TOML file
    config_data = load_config_from_toml(config_path)
    
    # Extract configuration values with defaults from pydantic settings
    app_config = config_data.get('app', {})
    server_config = config_data.get('server', {})
    cors_config = config_data.get('cors', {})
    api_config = config_data.get('api', {})
    db_config = config_data.get('database', {})

    # Override settings with config file values, fallback to pydantic settings
    app_name = APP_NAME
    app_version = app_config.get('version', settings.app_version)
    debug = app_config.get('debug', settings.debug)
    
    # API configuration
    openapi_url = api_config.get('openapi_url', "/openapi.json")
    docs_url = api_config.get('docs_url', "/docs")
    redoc_url = api_config.get('redoc_url', "/redoc")
    
    # Database configuration - set up engine
    database_url = db_config.get('url')
    if database_url:
        # Import here to avoid circular imports
        from app.dependencies import set_engine
        set_engine(database_url, debug)
    
    # Create FastAPI app
    app = FastAPI(
        title=app_name,
        version=app_version,
        openapi_url=openapi_url,
        docs_url=docs_url,
        redoc_url=redoc_url,
        debug=debug,
    )
    
    # Configure CORS
    allow_origins = cors_config.get('allow_origins', ["*"])
    allow_credentials = cors_config.get('allow_credentials', True)
    allow_methods = cors_config.get('allow_methods', ["*"])
    allow_headers = cors_config.get('allow_headers', ["*"])
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_credentials,
        allow_methods=allow_methods,
        allow_headers=allow_headers,
    )
    
    # Include API routes
    app.include_router(api_router, prefix="/api")
    
    # Store config in app state for access in routes
    app.state.config = config_data
    
    return app


# Create the app instance
# Check for config path from environment variable (used by CLI) or use default
config_path = os.getenv("MONI_CONFIG_PATH")
app = create_app(config_path)

# Static file paths
STATIC_DIR = Path(__file__).parent / "static"
DIST_DIR = STATIC_DIR / "dist"

# Check if Vue build exists (production mode)
USE_VUE_BUILD = DIST_DIR.exists() and (DIST_DIR / "index.html").exists()

if USE_VUE_BUILD:
    # Production: Serve Vue build from dist/
    # Mount assets directory for Vite-generated assets
    if (DIST_DIR / "assets").exists():
        app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")

    @app.get("/", response_class=HTMLResponse)
    async def root():
        """Serve Vue app index.html"""
        index_path = DIST_DIR / "index.html"
        return HTMLResponse(content=index_path.read_text(encoding="utf-8"))

    @app.get("/{path:path}", response_class=HTMLResponse)
    async def serve_spa(path: str):
        """Serve Vue app for all SPA routes"""
        # Try to serve static file first
        file_path = DIST_DIR / path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)

        # Otherwise serve index.html for SPA routing
        index_path = DIST_DIR / "index.html"
        return HTMLResponse(content=index_path.read_text(encoding="utf-8"))

else:
    # Development: Serve old static files (fallback during migration)

    @app.get("/", response_class=HTMLResponse)
    async def root():
        """Serve main HTML file from the app/static directory"""
        file_path = STATIC_DIR / "index.html"
        try:
            return HTMLResponse(content=file_path.read_text(encoding="utf-8"))
        except Exception as e:
            return HTMLResponse(
                content=f"<h1>500 - Server Error</h1><p>Could not read file: {str(e)}</p>",
                status_code=500
            )

    @app.get("/css/{file_name}", response_class=FileResponse)
    async def serve_css_file(file_name: str):
        """Serve CSS files from the app/static/css directory"""
        file_path = STATIC_DIR / "css" / file_name
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="CSS file not found")
        return FileResponse(path=file_path, media_type="text/css")

    @app.get("/js/{file_name}", response_class=FileResponse)
    async def serve_js_file(file_name: str):
        """Serve JavaScript files from the app/static/js directory"""
        file_path = STATIC_DIR / "js" / file_name
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="JavaScript file not found")
        return FileResponse(path=file_path, media_type="application/javascript")

    @app.get("/{path:path}", response_class=HTMLResponse)
    async def serve_spa(path: str):
        """Serve index.html for all frontend routes (SPA catch-all)"""
        valid_routes = ["home", "transactions", "assets", "assistant", "profile"]
        base_path = path.split("/")[0] if path else ""

        if base_path in valid_routes or path == "":
            file_path = STATIC_DIR / "index.html"
            try:
                return HTMLResponse(content=file_path.read_text(encoding="utf-8"))
            except Exception as e:
                return HTMLResponse(
                    content=f"<h1>500 - Server Error</h1><p>Could not read file: {str(e)}</p>",
                    status_code=500
                )

        return HTMLResponse(content="<h1>404 - Not Found</h1>", status_code=404)


def run_db_setup():
    """
    Database setup function for CLI command.
    Creates necessary tables and initializes the database.
    """
    import sys
    from pathlib import Path
    
    # Add project root to Python path
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    
    from app.dependencies import create_db_and_tables, get_engine
    
    print("Setting up Moni database...")
    
    # Check for config file first
    config_path = os.getenv("MONI_CONFIG_PATH")
    if config_path:
        config_data = load_config_from_toml(config_path)
        db_config = config_data.get('database', {})
        database_url = db_config.get('url')
        
        # Set up engine with config
        if database_url:
            from app.dependencies import set_engine
            set_engine(database_url)
    else:
        # No config file, will use default SQLite in user directory
        database_url = None
    
    # Create tables using the existing function
    create_db_and_tables(database_url=database_url)
    
    # Get the actual engine to show the URL
    engine = get_engine(database_url)
    actual_url = str(engine.url)
    
    print("✅ Database setup complete!")
    print(f"   Database location: {actual_url}")
    
    # Show next steps
    print("\nNext steps:")
    print("1. Start the server: moni serve")
    print("2. Visit http://localhost:8000/docs for API documentation")
    print("3. Or run directly: python -m app.main --setup-db")


def main():
    """
    Main entry point for command-line execution.
    Allows running the app with config file via: python -m app.main --config config.toml
    """
    parser = argparse.ArgumentParser(description="Moni - AI-powered personal finance tracking")
    parser.add_argument("--config", type=str, help="Path to TOML configuration file")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    parser.add_argument("--setup-db", action="store_true", help="Setup database and exit")
    
    args = parser.parse_args()
    
    if args.setup_db:
        # Set environment variable for config if provided
        if args.config:
            os.environ["MONI_CONFIG_PATH"] = args.config
        run_db_setup()
        return
    
    # Recreate app with config if specified
    global app
    app = create_app(args.config)
    
    # Import uvicorn here to avoid circular imports
    import uvicorn
    
    print(f"Starting Moni server on http://{args.host}:{args.port}")
    if args.config:
        print(f"   Using config: {args.config}")
    if args.reload:
        print("   Auto-reload enabled")
    
    # Show database info
    from app.dependencies import get_engine
    engine = get_engine()
    print(f"   Database: {engine.url}")
    
    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )


if __name__ == "__main__":
    main()
