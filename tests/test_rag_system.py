import unittest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

class TestRAGSystem(unittest.TestCase):
    # Test RAG system components
    
    def setUp(self):
        # Set up test fixtures
        self.clinic_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'clinic_info.json')
    
    def test_clinic_data_exists(self):
        # Test that clinic data file exists
        self.assertTrue(os.path.exists(self.clinic_data_path), 
                       "clinic_info.json should exist in data directory")
    
    def test_clinic_data_structure(self):
        # Test clinic data has required structure
        import json
        
        with open(self.clinic_data_path, 'r') as f:
            data = json.load(f)
        
        # Check main categories exist
        required_categories = ['clinic_details', 'insurance_and_billing', 'visit_preparation', 'policies']
        for category in required_categories:
            self.assertIn(category, data, f"clinic_info.json should contain {category}")
    
    def test_vector_store_initialization(self):
        # Test vector store can be initialized
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend', 'rag'))
            from vector_store import VectorStore
            
            vector_store = VectorStore(collection_name="test_collection")
            self.assertIsNotNone(vector_store)
            
            # Clean up test collection
            try:
                vector_store.reset_collection()
            except:
                pass
                
        except ImportError:
            self.skipTest("Vector store dependencies not available")
    
    def test_rag_system_basic_functionality(self):
        # Test basic RAG system functionality
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend', 'rag'))
            from faq_rag import initialize_rag_system
            
            rag_system = initialize_rag_system(self.clinic_data_path)
            self.assertIsNotNone(rag_system)
            
            # Test basic retrieval
            result = rag_system.retrieve_context("insurance")
            self.assertIn('retrieved_documents', result)
            self.assertGreater(len(result['retrieved_documents']), 0)
            
        except ImportError:
            self.skipTest("RAG system dependencies not available")


class TestAPIModels(unittest.TestCase):
    # Test Pydantic models for API
    
    def test_faq_query_model(self):
        # Test FAQ query model validation
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
            from models.schemas import FAQQuery
            
            # Valid query
            query = FAQQuery(question="What insurance do you accept?")
            self.assertEqual(query.question, "What insurance do you accept?")
            self.assertTrue(query.include_sources)
            
            # Query with conversation ID
            query_with_id = FAQQuery(
                question="What about parking?", 
                conversation_id="test-123",
                include_sources=False
            )
            self.assertEqual(query_with_id.conversation_id, "test-123")
            self.assertFalse(query_with_id.include_sources)
            
        except ImportError:
            self.skipTest("Pydantic models not available")


if __name__ == '__main__':
    unittest.main()