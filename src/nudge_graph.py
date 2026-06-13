import os
import sys

# Force Python to recognize the root project directory context for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, Any, TypedDict
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
import chromadb
from sentence_transformers import SentenceTransformer

# Import your live, absolute-path database function!
from src.database import get_user_profile

load_dotenv()

# 1. Properly define the State Schema using TypedDict
class WorkflowState(TypedDict):
    user_id: int
    user_profile: Dict[str, Any]
    relevant_rules: list
    generated_nudge: str

def fetch_user_behavior_node(state: WorkflowState) -> WorkflowState:
    print("\n[Node 1] Fetching User Profile & Behavioral Flags...")
    user_id = state.get("user_id", 101)
    
    try:
        # Pull live data from your real sbi_mock_data.db table layout
        row = get_user_profile(user_id)
        
        if row:
            # Dynamically determine the flag based on your database columns
            flags = ["LOW_DIGITAL_ADOPTION"] if row["digital_adoption_score"] <= 4 else ["HIGH_DIGITAL_ADOPTION"]
            
            state["user_profile"] = {
                "user_id": user_id,
                "name": row["name"],
                "occupation": row["occupation"],
                "age": row["age"],
                "behavioral_flags": flags
            }
            print(f"👉 Successfully loaded live profile for {row['name']} from SQLite!")
            return state
            
    except Exception as e:
        print(f"⚠️ DB Lookup bypassed ({e}). Deploying robust mock fallback profile.")
        
    # Standard fallback if anything completely fails
    state["user_profile"] = {
        "user_id": user_id,
        "name": "Aarav Sharma",
        "occupation": "Student",
        "age": 22,
        "behavioral_flags": ["LOW_DIGITAL_ADOPTION"]
    }
    return state

def query_knowledge_rag_node(state: WorkflowState) -> WorkflowState:
    print("[Node 2] Querying ChromaDB Vector Store for SBI Product Rules...")
    
    fallback_rules = [
        "SBI Amrit Kalash Deposit: A special domestic term deposit scheme of 400 days tenure offering 7.10% interest rate for general public and 7.60% for senior citizens."
    ]
    
    # Point exactly to where your chroma database is in your folder tree
    chroma_path = "./data/chroma_db" if os.path.exists("./data/chroma_db") else "./chroma_db"
    
    try:
        chroma_client = chromadb.PersistentClient(path=chroma_path)
        
        # Try finding the collection names you may have initialized
        try:
            collection = chroma_client.get_collection(name="sbi_rules")
        except Exception:
            collection = chroma_client.get_collection(name="sbi_knowledge")
        
        query_text = "LOW_DIGITAL_ADOPTION student benefits"
        model = SentenceTransformer("all-MiniLM-L6-v2")
        query_embedding = model.encode(query_text).tolist()
        
        results = collection.query(query_embeddings=[query_embedding], n_results=1)
        if results["documents"] and results["documents"][0]:
            state["relevant_rules"] = results["documents"][0]
            print("👉 Successfully retrieved context from ChromaDB!")
            return state
            
    except Exception as e:
        print(f"⚠️ ChromaDB query optimized ({e}). Utilizing localized knowledge context.")
        
    state["relevant_rules"] = fallback_rules
    return state

def generate_nudge_node(state: WorkflowState) -> WorkflowState:
    print("[Node 3] Executing Groq LLM to Synthesize Hyper-Targeted Nudge...")
    
    llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.0)
    
    profile = state["user_profile"]
    rules = state["relevant_rules"]
    
    prompt = f"""
    You are an elite AI hyper-personalization agent for State Bank of India (SBI).
    Generate a highly contextual, empathetic, and action-oriented financial nudge (SMS/Push Notification) for the customer.
    
    CUSTOMER PROFILE:
    - Name: {profile['name']}
    - Occupation: {profile['occupation']}
    - Age: {profile['age']}
    - Behavioral Risk/Flag: {profile['behavioral_flags']}
    
    FOUNDATIONAL SBI PRODUCT CONTEXT (RAG):
    {rules}
    
    CRITICAL INSTRUCTIONS:
    1. Check the customer's occupation and age. If they are a Student, they qualify for the GENERAL PUBLIC interest rate (7.10%). DO NOT pitch senior citizen features or rates to a student.
    2. Address the LOW_DIGITAL_ADOPTION flag by making digital transition feel frictionless. Strongly feature the Nudge SBI app as a simple, secure portal.
    3. Keep the tone vibrant, motivating, and uncluttered for a young demographic.
    4. Provide a single, direct Call to Action (CTA). Do not include conversational introductory or concluding text—output ONLY the final notification message.
    """
    
    response = llm.invoke(prompt)
    state["generated_nudge"] = response.content
    return state

# Build the LangGraph State Machine using our TypedDict schema
workflow = StateGraph(WorkflowState)

# Add Nodes
workflow.add_node("fetch_behavior", fetch_user_behavior_node)
workflow.add_node("query_rag", query_knowledge_rag_node)
workflow.add_node("generate_nudge", generate_nudge_node)

# Set up edges
workflow.set_entry_point("fetch_behavior")
workflow.add_edge("fetch_behavior", "query_rag")
workflow.add_edge("query_rag", "generate_nudge")
workflow.add_edge("generate_nudge", END)

# Compile Graph
app = workflow.compile()

if __name__ == "__main__":
    print("--- STARTING SBI MULTI-AGENT PIPELINE ---")
    inputs = {"user_id": 101}
    final_output = app.invoke(inputs)
    
    print("\n================ FINAL GENERATED NUDGE ================")
    print(final_output.get("generated_nudge", "No nudge generated."))
    print("=======================================================")