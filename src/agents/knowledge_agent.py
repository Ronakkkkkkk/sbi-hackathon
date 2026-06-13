import os
import sys
import chromadb
from chromadb.utils import embedding_functions

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

class KnowledgeAgent:
    def __init__(self):
        self.chroma_client = chromadb.PersistentClient(path="data/chroma_db")
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.chroma_client.get_or_create_collection(
            name="sbi_policy_faqs",
            embedding_function=self.embedding_fn
        )
        if self.collection.count() == 0:
            self._prime_knowledge_base()

    def _prime_knowledge_base(self):
        faq_path = "knowledge_base/sbi_faqs.txt"
        if not os.path.exists(faq_path):
            return
        with open(faq_path, "r") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
        ids = [f"faq_{i}" for i in range(len(lines))]
        self.collection.add(documents=lines, ids=ids)
        print(f"Indexed {len(lines)} rules into ChromaDB.")

    def query_knowledge(self, customer_query: str):
        results = self.collection.query(query_texts=[customer_query], n_results=1)
        if results and 'documents' in results and len(results['documents'][0]) > 0:
            return results['documents'][0][0]
        return "No matching guidelines found."

if __name__ == "__main__":
    agent = KnowledgeAgent()
    print("\n--- TESTING RAG VECTOR SEARCH ---")
    print(agent.query_knowledge("What is the interest rate for senior citizens?"))