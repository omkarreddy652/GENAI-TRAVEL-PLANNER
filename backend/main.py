import os
import google.generativeai as genai
import chromadb
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


# --- Set up Google API Key ---
# Warning will be printed on startup if not set
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    print("Warning: GOOGLE_API_KEY not set. Google generative calls will fail until the env var is provided.")
else:
    genai.configure(api_key=api_key)

# --- Set up ChromaDB (in-memory, for local testing) ---
db_client = chromadb.Client()
collection = db_client.get_or_create_collection(name="travel_data")

# --- This is a MOCK setup for RAG ---
# In a real app, you would add thousands of travel facts.
# We will add a few so you can see how RAG works.
collection.add(
    documents=[
        "Paris is famous for the Eiffel Tower and the Louvre Museum.",
        "Rome is known for the Colosseum, Roman Forum, and delicious pasta.",
        "Tokyo is a bustling metropolis with modern skyscrapers and historic temples.",
        "Hyderabad is famous for Charminar, Biryani, and the Golconda Fort."
    ],
    ids=["paris_01", "rome_01", "tokyo_01", "hyderabad_01"]
)
# --- End of MOCK setup ---

app = FastAPI()

# --- Set up CORS ---
# This allows your frontend to make requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"], # Allow your React app's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# This class defines the JSON payload your API expects
class Query(BaseModel):
    prompt: str

@app.post("/generate-itinerary")
def generate_itinerary(query: Query):
    print(f"Received query: {query.prompt}")

    # --- This is the "Retrieval" part of RAG ---
    # 1. Search your vector DB for relevant facts
    try:
        results = collection.query(
            query_texts=[query.prompt],
            n_results=1 # Get the top 1 relevant fact
        )
        context = results['documents'][0][0] # Get the text of the fact
        print(f"Found context: {context}")
    except Exception as e:
        print(f"!!! CHROMA DB ERROR: {e}")
        context = "No specific context found." # Fallback context

    # --- This is the "Augmented Generation" part of RAG ---
    # 2. Build a new prompt for Gemini, "augmenting" it with the context
    augmented_prompt = f"""
    Context: {context}

    please create a travel itinerary travel plan for user for his trip to {query.prompt}.
    
    reply with answer alone dont give trailing or initial greetings like hello hi and here is your anser kind of this.

    avoid:
       - giving markdwon formatting gve only desctription
       - dont give trailing or initial greetings like hello hi etc.
       - avoid using fillers like here is your answer and other unrelated info.
    """

    # 3. Call the Google Gemini API
    # This entire 'try' block must be indented inside the function
    try:
        if not api_key:
            # Check if key is missing
            raise ValueError("GOOGLE_API_KEY is not set.")
            
        model = genai.GenerativeModel('gemini-flash-lite-latest')
        response = model.generate_content(augmented_prompt)
        print("Successfully got response from Gemini.",response)
        
        # This return MUST be inside the 'try' block
        return {"itinerary": response.text} 
        
    except Exception as e:
        # This 'except' block MUST also be indented inside the function
        # This new line will print the REAL error to your terminal
        print(f"!!! AN ERROR OCCURRED: {e}") 
        raise HTTPException(status_code=500, detail="Failed to generate itinerary")