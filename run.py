"""
Entry point for running the FastAPI ALPR application
"""
import uvicorn
import sys
from app.config import HOST, PORT, DEBUG

if __name__ == "__main__":
    try:
        print(f"Starting ALPR FastAPI server on {HOST}:{PORT}")
        print(f"API Documentation available at http://{HOST}:{PORT}/docs")
        
        uvicorn.run(
            "app.main:app",
            host=HOST,
            port=PORT,
            reload=DEBUG,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nServer shutdown requested")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {str(e)}")
        sys.exit(1)
