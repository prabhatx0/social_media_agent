from orchestrator import run_agent_workflow
import json

# --- Define Your Command in Plain English ---
# You can test with a URL...
my_command = "Analyze the content at 'https://blog.google/technology/ai/google-gemini-ai/' and then create 2 tweets and 1 LinkedIn post about Gemini AI."

# ...or you can test with a local PDF file
# my_command = "Please read the attached 'sample.pdf' and create 3 tweets about its main topics."


# --- Run the Agent ---
if __name__ == "__main__":
    results = run_agent_workflow(my_command)

    # Pretty-print the final JSON output
    print("\n\n--- FINAL AGENT OUTPUT ---")
    print(json.dumps(results, indent=2))