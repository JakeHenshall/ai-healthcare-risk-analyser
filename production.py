"""
Production configuration and deployment script for AI Healthcare Risk Analyser.
Use this for production deployments with proper security settings.
"""

import os
from app import app

# Production environment variables
os.environ.setdefault("ENVIRONMENT", "production")

# Override development settings for production
if __name__ == "__main__":
    import uvicorn
    
    # Production server configuration
    uvicorn.run(
        "app:app",
        host="0.0.0.0",  # nosec B104 - Intentional for containerized deployment behind reverse proxy
        port=int(os.environ.get("PORT", 8000)),
        workers=int(os.environ.get("WORKERS", 4)),  # Multiple workers for production
        access_log=True,
        log_level="info",
        # SSL configuration (uncomment when you have certificates)
        # ssl_keyfile="/path/to/keyfile.pem",
        # ssl_certfile="/path/to/certfile.pem",
    )
