import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def test_gemini():
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not found in environment variables.")
        return

    print(f"✅ GOOGLE_API_KEY found (starts with {api_key[:4]}...)")
    
    try:
        genai.configure(api_key=api_key)
        
        print("Listing available models...")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
        
        # Try a fallback if flash fails
        model_name = 'gemini-2.5-flash'
        print(f"\nAttempting to generate content with {model_name}...")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'Hello, World!'")
        print(f"Response: {response.text}")
        print("✅ Gemini API call successful.")
    except Exception as e:
        print(f"❌ Gemini API call failed: {e}")

if __name__ == "__main__":
    test_gemini()
