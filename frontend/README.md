# Clinic FAQ Chat Frontend

A modern, responsive chat interface for the HealthCare Plus Clinic FAQ system.

## Features

- **Modern UI**: Clean, professional design with gradient backgrounds
- **Real-time Chat**: Interactive conversation with the clinic FAQ bot
- **Responsive Design**: Works on desktop and mobile devices
- **Typing Indicators**: Shows when the bot is processing your question
- **Error Handling**: Graceful error messages for connection issues
- **Conversation Continuity**: Maintains context for follow-up questions

## How to Use

1. **Start the Backend**: Make sure the FastAPI server is running on `localhost:8000`
   ```bash
   python run_server.py
   ```

2. **Open the Frontend**: Open `frontend/index.html` in your web browser
   - Double-click the file in File Explorer
   - Or drag and drop into your browser
   - Or use a local server (recommended for better functionality)

3. **Start Chatting**: Type your questions about the clinic in the input field

## Browser Compatibility

- Chrome 70+
- Firefox 65+
- Safari 12+
- Edge 79+

## API Integration

The frontend connects to the backend API at `http://localhost:8000/api/ask-faq` with POST requests containing:
```json
{
  "question": "Your question here"
}
```

## Development

To modify the frontend:
- Edit `frontend/index.html` for HTML/CSS/JavaScript changes
- The styling uses modern CSS with gradients and animations
- JavaScript handles API communication and UI updates

## Troubleshooting

- **CORS Issues**: If you get CORS errors, make sure the backend has CORS enabled
- **Connection Failed**: Ensure the backend server is running on localhost:8000
- **Blank Page**: Check browser console for JavaScript errors