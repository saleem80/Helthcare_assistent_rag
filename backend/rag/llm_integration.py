"""
Simple LLM integration for clinic FAQ responses
"""

from groq import Groq
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class LLMProvider:
    # Groq LLM for generating FAQ responses

    def __init__(self, api_key: Optional[str] = None, model: str = "llama-3.1-8b-instant"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found")

        self.client = Groq(api_key=self.api_key)
        self.model = model

        # Simple system prompt
        self.system_prompt = """You are a helpful assistant for HealthCare Plus Clinic.
        Answer questions using ONLY the provided clinic information.
        Be accurate, professional, and empathetic.
        If you don't have enough information, say so politely."""

    def generate_response(self, query: str, context: str) -> str:
        # Generate response using Groq API
        user_message = f"""
        Question: {query}

        Clinic Information:
        {context}

        Answer based only on the clinic information above.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                max_tokens=500
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            return f"Sorry, I'm having technical issues. Please call the clinic at (555) 123-4567. Error: {str(e)}"
