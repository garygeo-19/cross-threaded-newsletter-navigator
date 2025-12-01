import os
import google.generativeai as genai
from typing import List, Dict, Any
import json
import re
import time
import random

class LLMClient:
    def __init__(self, rate_limit_delay: float = 0.01):
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            print("WARNING: GOOGLE_API_KEY not found in environment variables.")
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        self.rate_limit_delay = rate_limit_delay

    def _generate_with_retry(self, prompt, **kwargs):
        max_retries = 5
        base_delay = 10
        
        # Proactive rate limiting
        time.sleep(self.rate_limit_delay)
        
        for attempt in range(max_retries):
            try:
                return self.model.generate_content(prompt, request_options={'timeout': 60}, **kwargs)
            except Exception as e:
                if "429" in str(e) or "Quota exceeded" in str(e):
                    delay = base_delay * (2 ** attempt) + random.uniform(0, 5)
                    print(f"Rate limit hit. Retrying in {delay:.2f}s...")
                    time.sleep(delay)
                else:
                    raise e
        raise Exception("Max retries exceeded for LLM call.")

    def extract_stories(self, text: str) -> List[Dict[str, Any]]:
        """
        Extracts distinct stories from the newsletter text using Gemini.
        Returns a list of dictionaries with 'title', 'summary', and 'tags'.
        """
        if not os.environ.get("GOOGLE_API_KEY"):
            return []

        prompt = f"""
        You are an expert news parser. Your goal is to **exhaustively** extract every distinct news story, article, or topic from the newsletter.

        **CRITICAL INSTRUCTIONS:**
        1.  **DO NOT** summarize the entire newsletter into one item.
        2.  **SPLIT** the content into as many distinct stories as possible.
        3.  For "TLDR" or list-style newsletters, treat **each** bullet point, headline, or section as a separate story.
        4.  If a section is just a list of links without summaries, group them if they are related, or skip if trivial.
        5.  Ignore administrative text (unsubscribe links, ads, sponsors).

        For each extracted story, provide:
        1.  **Title**: A concise, descriptive title.
        2.  **Summary**: A detailed summary (2-10 sentences). Capture key facts.
        3.  **Tags**: A list of relevant tags.

        Return the output as a valid JSON list of objects. 
        Example format:
        [
            {{
                "title": "Story 1 Title",
                "summary": "Summary of story 1...",
                "tags": ["Tag1"]
            }},
            {{
                "title": "Story 2 Title",
                "summary": "Summary of story 2...",
                "tags": ["Tag2"]
            }}
        ]

        Newsletter Content:
        {text[:50000]} 
        """
        # Truncate to avoid context limit issues if extremely long, though 1.5 Flash has huge context.

        try:
            response = self._generate_with_retry(prompt, generation_config={"response_mime_type": "application/json"})
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return []

    def summarize_cluster(self, stories_text: str) -> Dict[str, str]:
        """
        Generates a synthesized summary and title for a group of stories.
        Returns a dict with 'title' and 'summary'.
        """
        if not os.environ.get("GOOGLE_API_KEY"):
            return {"title": "LLM Unavailable", "summary": "LLM Summary Unavailable (No API Key)"}

        prompt = f"""
        You are an expert news editor. Your task is to synthesize the following group of related news stories into a single, cohesive narrative.

        **Instructions:**
        1.  Read the summaries of the individual stories below.
        2.  Identify the common theme or thread connecting them.
        3.  **Title**: Create a catchy, descriptive headline (max 10 words) that captures the essence of the cluster.
        4.  **Summary**: Write a **concise paragraph (3-5 sentences)** that summarizes the key developments. Focus on facts.
        5.  Do NOT start with "This cluster contains...". Start directly with the news.

        Return the result as a valid JSON object:
        {{
            "title": "Your Headline Here",
            "summary": "Your summary paragraph here."
        }}

        Stories:
        {stories_text[:50000]}
        """

        try:
            response = self._generate_with_retry(prompt, generation_config={"response_mime_type": "application/json"})
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling LLM for summary: {e}")
            return {"title": "Error Generating Title", "summary": "Error generating summary."}

    def classify_cluster(self, text: str, taxonomy: Dict[str, Any]) -> List[str]:
        """
        Classifies the cluster text into tags based on the provided taxonomy descriptions.
        """
        if not os.environ.get("GOOGLE_API_KEY"):
            return ["General"]

        # Construct a description of the taxonomy for the prompt
        taxonomy_desc = ""
        for tag, data in taxonomy.items():
            taxonomy_desc += f"- {tag}: {data.get('description', 'No description')}\n"

        prompt = f"""
        You are an expert news classifier. Your task is to categorize the following news cluster into one or more of the provided categories.

        **Taxonomy Categories:**
        {taxonomy_desc}

        **Instructions:**
        1.  Read the news cluster text below.
        2.  Select the **most relevant** categories from the list above.
        3.  Only select a category if the content strongly matches its description.
        4.  If no specific category fits well, use "General".
        5.  Return the result as a JSON list of strings, e.g., ["Tech", "AI"].

        **News Cluster:**
        {text[:10000]}
        """

        try:
            response = self._generate_with_retry(prompt, generation_config={"response_mime_type": "application/json"})
            tags = json.loads(response.text)
            # Validate tags against taxonomy
            valid_tags = [t for t in tags if t in taxonomy or t == "General"]
            return valid_tags if valid_tags else ["General"]
        except Exception as e:
            print(f"Error calling LLM for classification: {e}")
            return ["General"]
