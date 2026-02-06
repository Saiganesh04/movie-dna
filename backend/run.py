"""
CineMind Server Runner
Entry point for running the FastAPI server with uvicorn.
"""

import uvicorn

from app.config import get_settings

settings = get_settings()

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║   🎬 CINEMIND — AI Movie Intelligence Platform            ║
    ║                                                           ║
    ║   "Every movie has a DNA. Discover yours."                ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning",
    )
