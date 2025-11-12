# Clinic FAQ System

Simple RAG-based FAQ system for HealthCare Plus Clinic. Answers questions using clinic data to avoid making stuff up.

## What it does

- Takes clinic FAQ data and puts it in a vector database
- Has an API endpoint `/api/ask-faq` that answers questions
- Uses retrieved context to generate accurate responses
- Handles follow-up questions like "what about parking?"
- Shows 2-3 sample Q&A interactions

## Setup

1. Install Python stuff:
```bash
pip install -r requirements.txt
```

2. Get a free Groq API key from https://console.groq.com/keys

3. Set up environment:
```bash
cp .env.example .env
# Add your GROQ_API_KEY to .env
```

4. Run the test:
```bash
python test_faq_system.py
```

5. Or start the API server:
```bash
cd backend
python main.py
```

## API Usage

```bash
curl -X POST "http://localhost:8000/api/ask-faq" \
  -H "Content-Type: application/json" \
  -d '{"question": "What insurance do you accept?"}'
```

## Frontend Chat Interface

A modern web-based chat interface is included for easy interaction:

1. Start the API server:
```bash
python run_server.py
```

2. Open the chat interface:
```bash
# Windows
open_frontend.bat

# Or manually open frontend/index.html in your browser
```

The frontend provides:
- Real-time chat with the FAQ bot
- Responsive design for desktop and mobile
- Typing indicators and error handling
- Conversation continuity for follow-up questions

## Files

- `backend/main.py` - FastAPI server
- `backend/api/faq.py` - FAQ endpoint
- `backend/rag/` - RAG system components
- `data/clinic_info.json` - Clinic FAQ data
- `frontend/index.html` - Chat interface
- `frontend/README.md` - Frontend documentation
- `test_faq_system.py` - Demo script
- `run_server.py` - Server startup script
- `open_frontend.bat` - Frontend launcher
