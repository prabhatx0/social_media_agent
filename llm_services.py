import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# --- Configuration and Initialization ---
try:
    load_dotenv()
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY not found in .env file or environment variables.")
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash') # Using the latest Flash model for speed
except Exception as e:
    print(f"Error during initialization: {e}")
    model = None

def parse_command_to_plan(command: str) -> dict:
    """
    Uses the LLM to parse a natural language command into a structured JSON plan.
    """
    if not model:
        return {"error": "LLM model not initialized."}

    prompt = f"""
    You are an intelligent assistant for a social media agent. Your task is to parse a user's command
    into a structured JSON object. The user will provide a command to generate social media content.

    The JSON output must have the following structure:
    {{
      "source": "The URL or file path provided by the user.",
      "tasks": [
        {{
          "platform": "The social media platform (e.g., 'twitter', 'linkedin').",
          "quantity": "The number of posts to generate for this platform.",
          "focus": "The specific angle or topic to focus on (e.g., 'eco-friendly features')."
        }}
      ]
    }}

    Analyze the following user command and convert it into the JSON structure described above.
    Respond ONLY with the JSON object and nothing else.

    User Command: "{command}"
    """

    try:
        response = model.generate_content(prompt)
        # Clean up the response to ensure it's valid JSON
        json_string = response.text.strip().replace('```json', '').replace('```', '').strip()
        plan = json.loads(json_string)
        return plan
    except (json.JSONDecodeError, Exception) as e:
        print(f"Error parsing command to plan: {e}")
        return {"error": "Failed to generate or parse a valid plan."}


def summarize_text(content: str, focus: str) -> str:
    """
    Summarizes the provided text with a specific focus.
    """
    if not model:
        return "Error: LLM model not initialized."

    prompt = f"""
    Please summarize the following content. The summary should be concise, informative, and easy to understand.
    Pay special attention to and highlight any details related to this specific focus: "{focus}".

    Content to Summarize:
    ---
    {content}
    ---
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error during summarization: {e}")
        return f"Error summarizing content: {e}"


def generate_social_posts(summary: str, platform: str, quantity: int) -> list[str]:
    """
    Generates a specified number of social media posts for a given platform.
    """
    if not model:
        return ["Error: LLM model not initialized."]

    # Platform-specific instructions
    platform_instructions = {
        "twitter": "Each post must be under 280 characters and include 2-3 relevant hashtags.",
        "linkedin": "Each post should be professional, between 100-200 words, and encourage discussion."
    }
    instruction = platform_instructions.get(platform.lower(), "Each post should be engaging and well-written.")
   
    prompt = f"""
    You are a professional social media copywriter. Based on the following summary, generate {quantity}
    social media post(s) for the {platform.capitalize()} platform.

    {instruction}

    Return your response as a JSON array of strings, where each string is a single post. For example: ["Post 1", "Post 2"].
    Respond ONLY with the JSON array and nothing else.

    Product Summary:
    ---
    {summary}
    ---
    """

    try:
        response = model.generate_content(prompt)
        # Clean up the response to ensure it's valid JSON
        json_string = response.text.strip().replace('```json', '').replace('```', '').strip()
        posts = json.loads(json_string)
        return posts
    except (json.JSONDecodeError, Exception) as e:
        print(f"Error generating social posts: {e}")
        return [f"Error: Could not generate posts for {platform}."]