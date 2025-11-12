from fastapi import APIRouter, HTTPException
from typing import Dict, Any

# Import models
try:
    # Try relative imports (when run as module)
    from ..models.schemas import FAQQuery, FAQResponse
    # Import RAG components
    from ..rag.faq_rag import initialize_rag_system, ConversationContextManager
    from ..rag.llm_integration import LLMProvider
except ImportError:
    # Fall back to absolute imports (when run directly)
    import sys
    import os
    current_dir = os.path.dirname(__file__)
    parent_dir = os.path.dirname(current_dir)
    sys.path.insert(0, parent_dir)
    from models.schemas import FAQQuery, FAQResponse
    from rag.faq_rag import initialize_rag_system, ConversationContextManager
    from rag.llm_integration import LLMProvider

# Global variables
rag_system = None
llm_provider = None
conversation_manager = ConversationContextManager()

router = APIRouter(prefix="/api", tags=["FAQ"])


def get_rag_system():
    """Get RAG system instance"""
    global rag_system
    if rag_system is None:
        # Use absolute path to clinic data at root level
        clinic_data_path = os.path.join(os.path.dirname(__file__), "../../data/clinic_info.json")
        clinic_data_path = os.path.abspath(clinic_data_path)
        rag_system = initialize_rag_system(clinic_data_path)
    return rag_system


def get_llm_provider():
    """Get LLM provider instance"""
    global llm_provider
    if llm_provider is None:
        try:
            llm_provider = LLMProvider()
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail="LLM service unavailable. Check GROQ_API_KEY."
            )
    return llm_provider


@router.post("/ask-faq", response_model=FAQResponse)
async def ask_faq(query: FAQQuery):

    try:
        # Get components
        rag_sys = get_rag_system()
        llm = get_llm_provider()

        # Enhance query for follow-ups
        enhanced_query = conversation_manager.enhance_followup_query(query.question)

        # Get context from vector DB
        retrieved_data = rag_sys.retrieve_context(enhanced_query)
        relevant_docs = rag_sys.filter_relevant_context(retrieved_data)
        context = rag_sys.format_context_for_llm(relevant_docs)

        # Generate response
        response_text = llm.generate_response(query.question, context)

        # Update conversation topic
        categories = rag_sys.get_context_categories(retrieved_data)
        conversation_manager.update_topic(categories)

        # Return response
        return FAQResponse(
            query=query.question,
            response=response_text,
            context_categories=categories,
            num_sources=len(relevant_docs),
            conversation_id=query.conversation_id or "default"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )
