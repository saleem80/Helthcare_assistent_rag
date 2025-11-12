from typing import List, Dict, Any, Optional
import json
import os

try:
    # For package imports
    from .vector_store import VectorStore
    from .embeddings import get_embedding_generator
except ImportError:
    # For standalone testing
    from vector_store import VectorStore
    from embeddings import get_embedding_generator


class ConversationContextManager:
    # Basic context tracking for follow-up questions

    def __init__(self):
        self.last_topic = None

    def enhance_followup_query(self, query: str) -> str:
        # Add context to follow-up questions
        followup_indicators = ["what about", "and", "also", "tell me about"]
        is_followup = any(indicator in query.lower() for indicator in followup_indicators)

        if is_followup and self.last_topic:
            return f"{query} related to {self.last_topic}"
        return query

    def update_topic(self, categories: List[str]):
        # Update the last discussed topic
        if categories:
            self.last_topic = categories[0]


class RAGSystem:
    """Simple retrieval-augmented generation for FAQs"""

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.embedding_generator = get_embedding_generator()

    def retrieve_context(self, query: str, n_results: int = 3) -> Dict[str, Any]:
        # Get relevant context from vector database
        results = self.vector_store.search(query, n_results=n_results)

        retrieved_docs = []
        for i, doc in enumerate(results['documents'][0]):
            retrieved_docs.append({
                'content': doc,
                'metadata': results['metadatas'][0][i],
                'similarity_score': 1.0  # simplified scoring
            })

        return {
            'retrieved_documents': retrieved_docs,
            'query': query
        }

    def filter_relevant_context(self, retrieved_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        # Keep only relevant documents
        return retrieved_data['retrieved_documents']

    def format_context_for_llm(self, docs: List[Dict[str, Any]]) -> str:
        # Format docs for LLM input
        context_parts = []
        for doc in docs:
            context_parts.append(doc['content'])

        return "\n\n".join(context_parts)

    def get_context_categories(self, retrieved_data: Dict[str, Any]) -> List[str]:
        # Extract categories from retrieved docs
        categories = set()
        for doc in retrieved_data['retrieved_documents']:
            category = doc['metadata'].get('category', 'unknown')
            categories.add(category)

        return list(categories)


def initialize_rag_system(clinic_data_path: Optional[str] = None) -> RAGSystem:
    # Setup the RAG system
    vector_store = VectorStore()

    # Load data if path provided and collection is empty
    if clinic_data_path and vector_store.get_collection_count() == 0:
        from .vector_store import ingest_clinic_data
        ingest_clinic_data(vector_store, clinic_data_path)

    return RAGSystem(vector_store)


if __name__ == "__main__":
    # Import for standalone testing
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    
    from vector_store import VectorStore, ingest_clinic_data
    from embeddings import get_embedding_generator
    
    # Test the RAG system
    clinic_data_path = os.path.join(os.path.dirname(__file__), "../../data/clinic_info.json")
    clinic_data_path = os.path.abspath(clinic_data_path)
    rag_system = initialize_rag_system(clinic_data_path)
    
    # Test retrieval
    test_queries = [
        "What insurance do you accept?",
        "Where is the clinic located?",
        "What are your hours?",
        "What should I bring to my first visit?"
    ]
    
    for query in test_queries:
        print(f"\n" + "="*50)
        print(f"Query: {query}")
        print("="*50)
        
        # Retrieve context
        context = rag_system.retrieve_context(query)
        relevant_docs = rag_system.filter_relevant_context(context)
        formatted_context = rag_system.format_context_for_llm(relevant_docs)
        
        print(f"Found {len(relevant_docs)} relevant documents")
        print(f"\nFormatted context:\n{formatted_context}")
    
    # Test conversation context manager
    print(f"\n" + "="*50)
    print("Testing conversation context manager")
    print("="*50)
    
    context_manager = ConversationContextManager()
    
    # Simulate conversation
    context1 = rag_system.retrieve_context("Where is the clinic?")
    categories1 = rag_system.get_context_categories(context1)
    context_manager.add_interaction("Where is the clinic?", categories1, [], "The clinic is located...")
    
    # Follow-up question
    followup_query = "What about parking?"
    enhanced_query = context_manager.enhance_followup_query(followup_query)
    print(f"Original query: {followup_query}")
    print(f"Enhanced query: {enhanced_query}")
    print(f"Is follow-up: {context_manager.is_followup_question(followup_query)}")