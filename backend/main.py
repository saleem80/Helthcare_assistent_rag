from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

# Import API routes
try:
    # Try relative imports (when run as module)
    from .api.faq import router as faq_router
except ImportError:
    # Fall back to absolute imports (when run directly)
    import sys
    import os
    sys.path.append(os.path.dirname(__file__))
    from api.faq import router as faq_router

# Create FastAPI app
app = FastAPI(
    title="Clinic FAQ System",
    description="Simple FAQ system for HealthCare Plus Clinic",
    version="1.0.0"
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(faq_router)

# Root endpoint
@app.get("/")
async def root():
    """Basic info about the service"""
    return {
        "service": "Clinic FAQ System",
        "description": "Answers questions about HealthCare Plus Clinic",
        "version": "1.0.0",
        "endpoint": "/api/ask-faq"
    }

# Startup check
# @app.on_event("startup")
# async def startup_event():
#     """Check if everything is ready"""
#     try:
#         if not os.getenv("GROQ_API_KEY"):
#             print("Warning: GROQ_API_KEY not set")
#
#         clinic_data_path = "./data/clinic_info.json"
#         if not os.path.exists(clinic_data_path):
#             print(f"Warning: Clinic data not found at {clinic_data_path}")
#         else:
#             print("Clinic data found, system ready")
#     except Exception as e:
#         print(f"Error during startup: {e}")
#         import traceback
#         traceback.print_exc()
    """Check if everything is ready"""
    if not os.getenv("GROQ_API_KEY"):
        print("Warning: GROQ_API_KEY not set")

    clinic_data_path = "./data/clinic_info.json"
    if not os.path.exists(clinic_data_path):
        print(f"Warning: Clinic data not found at {clinic_data_path}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
