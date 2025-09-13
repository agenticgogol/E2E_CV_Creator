import os
from langchain_fireworks import ChatFireworks

# Initialize Fireworks AI client
def get_fireworks_client():
    api_key = os.getenv("FIREWORKS_API_KEY")
    if not api_key:
        raise ValueError("FIREWORKS_API_KEY environment variable is required")
    
    return ChatFireworks(
        fireworks_api_key=api_key,
        model="accounts/fireworks/models/llama-v3p1-70b-instruct",
        temperature=0.1,
        max_tokens=4000
    )

# Client for analysis tasks
client_analyzer = get_fireworks_client()

# Client for CV generation
client_generator = get_fireworks_client()