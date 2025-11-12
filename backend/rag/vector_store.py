import chromadb
from chromadb.config import Settings
import os
from typing import List, Dict, Any
import json


class VectorStore:
    """ChromaDB vector store for clinic FAQ data"""
    
    def __init__(self, collection_name: str = "clinic_faq", persist_directory: str = None):
        self.collection_name = collection_name
        
        # Use root-level data directory if not specified
        if persist_directory is None:
            persist_directory = os.path.join(os.path.dirname(__file__), "../../data/vectordb")
            persist_directory = os.path.abspath(persist_directory)
        
        self.persist_directory = persist_directory
        
        # Create persist directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(collection_name)
        except (ValueError, chromadb.errors.NotFoundError):
            # Collection doesn't exist, create it
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "HealthCare Plus Clinic FAQ data"}
            )
    
    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]], ids: List[str]):
        """Add documents to the vector store"""
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def search(self, query: str, n_results: int = 5) -> Dict[str, Any]:
        """Search for similar documents"""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        return results
    
    def reset_collection(self):
        """Reset the collection (for development/testing)"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "HealthCare Plus Clinic FAQ data"}
        )
    
    def get_collection_count(self) -> int:
        """Get the number of documents in the collection"""
        return self.collection.count()


def flatten_clinic_data(clinic_data: Dict[str, Any], parent_key: str = "") -> List[Dict[str, Any]]:
    """
    Flatten the nested clinic data structure into individual documents for vector storage
    """
    documents = []
    
    def _flatten_recursive(obj, prefix=""):
        if isinstance(obj, dict):
            for key, value in obj.items():
                new_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    _flatten_recursive(value, new_key)
                elif isinstance(value, list):
                    # Handle lists specially
                    if all(isinstance(item, str) for item in value):
                        # List of strings - create one document
                        content = f"{new_key.replace('_', ' ').title()}: {', '.join(value)}"
                        documents.append({
                            "content": content,
                            "category": new_key.split('.')[0],
                            "subcategory": new_key,
                            "type": "list"
                        })
                    else:
                        # List of complex objects
                        for i, item in enumerate(value):
                            if isinstance(item, dict):
                                _flatten_recursive(item, f"{new_key}.{i}")
                            else:
                                content = f"{new_key.replace('_', ' ').title()}: {str(item)}"
                                documents.append({
                                    "content": content,
                                    "category": new_key.split('.')[0],
                                    "subcategory": new_key,
                                    "type": "list_item"
                                })
                else:
                    # Simple value
                    content = f"{new_key.replace('_', ' ').title()}: {str(value)}"
                    documents.append({
                        "content": content,
                        "category": new_key.split('.')[0],
                        "subcategory": new_key,
                        "type": "simple"
                    })
    
    _flatten_recursive(clinic_data)
    return documents


def ingest_clinic_data(vector_store: VectorStore, clinic_data_path: str):
    # Ingest clinic FAQ data into the vector store
    # Load clinic data
    with open(clinic_data_path, 'r', encoding='utf-8') as f:
        clinic_data = json.load(f)
    
    # Flatten the data structure
    documents = flatten_clinic_data(clinic_data)
    
    # Prepare data for vector store
    doc_contents = []
    metadatas = []
    ids = []
    
    for i, doc in enumerate(documents):
        doc_contents.append(doc["content"])
        metadatas.append({
            "category": doc["category"],
            "subcategory": doc["subcategory"],
            "type": doc["type"]
        })
        ids.append(f"doc_{i}")
    
    # Add to vector store
    vector_store.add_documents(doc_contents, metadatas, ids)
    
    return len(documents)


if __name__ == "__main__":
    # Test the vector store setup
    vector_store = VectorStore()
    
    # Reset collection for clean start
    vector_store.reset_collection()
    
    # Ingest clinic data
    clinic_data_path = os.path.join(os.path.dirname(__file__), "../../data/clinic_info.json")
    clinic_data_path = os.path.abspath(clinic_data_path)
    num_docs = ingest_clinic_data(vector_store, clinic_data_path)
    
    print(f"Ingested {num_docs} documents into vector store")
    print(f"Collection now has {vector_store.get_collection_count()} documents")
    
    # Test search
    test_query = "What insurance do you accept?"
    results = vector_store.search(test_query)
    print(f"\nTest search for: '{test_query}'")
    for i, doc in enumerate(results['documents'][0]):
        print(f"{i+1}. {doc}")