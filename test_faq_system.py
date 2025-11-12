import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_faq_system():
    # Test the FAQ system with sample questions

    try:
        from backend.rag.faq_rag import initialize_rag_system, ConversationContextManager
        from backend.rag.llm_integration import LLMProvider

        print("Testing Clinic FAQ System")
        print("=" * 50)

        # Initialize system
        print("Setting up RAG system...")
        rag_system = initialize_rag_system("./data/clinic_info.json")
        print(f"Loaded {rag_system.vector_store.get_collection_count()} documents")

        # Try to use real LLM, fallback to mock
        try:
            llm = LLMProvider()
            print("Using Groq LLM")
        except:
            print("No API key found, using mock responses")
            class MockLLM:
                def generate_response(self, query, context):
                    return f"Mock response for: {query[:50]}..."
            llm = MockLLM()

        # Simple conversation manager
        conv_manager = ConversationContextManager()

        # Test questions
        test_questions = [
            "What insurance do you accept?",
            "Where is the clinic located?",
            "What about parking?",
            "What should I bring to my first visit?",
            "What are your hours?"
        ]

        print("\nTesting sample questions:")
        print("-" * 30)

        for i, question in enumerate(test_questions, 1):
            print(f"\nQ{i}: {question}")

            # Enhance follow-up questions
            enhanced = conv_manager.enhance_followup_query(question)

            # Get context
            retrieved = rag_system.retrieve_context(enhanced)
            docs = rag_system.filter_relevant_context(retrieved)
            context = rag_system.format_context_for_llm(docs)

            # Generate response
            response = llm.generate_response(question, context)
            print(f"A{i}: {response[:100]}...")

            # Update conversation
            categories = rag_system.get_context_categories(retrieved)
            conv_manager.update_topic(categories)

        print("\n Test completed successfully!")

    except Exception as e:
        print(f" Error: {e}")

if __name__ == "__main__":
    test_faq_system()
