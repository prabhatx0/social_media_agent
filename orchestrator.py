# Import our custom modules
from llm_services import parse_command_to_plan, summarize_text, generate_social_posts
from tools import scraper, document_parser

def run_agent_workflow(command: str) -> dict:
    """
    Runs the full agent workflow from command to content generation.

    Args:
        command (str): The user's natural language command.

    Returns:
        A dictionary containing the results of the workflow, including the plan,
        summary, and generated posts.
    """
    print("🤖 Agent workflow started...")

    # 1. Parse the command into a structured plan
    print("\nSTEP 1: Parsing your command into a plan...")
    plan = parse_command_to_plan(command)
    if "error" in plan:
        print(f"Error in Step 1: {plan['error']}")
        return {"error": plan['error']}
    print("✅ Plan created successfully:")
    print(plan)

    # 2. Extract content using the appropriate tool
    print("\nSTEP 2: Extracting content from the source...")
    source = plan.get("source")
    extracted_text, image_paths = "", []

    if source.startswith('http'):
        extracted_text, image_paths = scraper.scrape_website(source)
    elif source.endswith('.pdf'):
        extracted_text, image_paths = document_parser.parse_pdf(source)
    else:
        error_msg = "Unsupported source type. Please provide a website URL or a PDF file path."
        print(f"Error in Step 2: {error_msg}")
        return {"error": error_msg}

    if not extracted_text:
        error_msg = f"Failed to extract content from source: {source}"
        print(f"Error in Step 2: {error_msg}")
        return {"error": error_msg}
    print(f"✅ Content extracted successfully. (First 100 chars: '{extracted_text[:100].strip()}...')")


    # 3. Summarize the extracted content
    print("\nSTEP 3: Summarizing the content with LLM...")
    # For simplicity, we use the focus from the first task to guide the summary
    focus = plan.get("tasks", [{}])[0].get("focus", "general summary")
    summary = summarize_text(extracted_text, focus)
    if summary.startswith("Error"):
        print(f"Error in Step 3: {summary}")
        return {"error": summary}
    print("✅ Summary generated successfully:")
    print(summary)


    # 4. Generate social media posts for each task in the plan
    print("\nSTEP 4: Generating social media posts...")
    generated_posts = {}
    for task in plan.get("tasks", []):
        platform = task.get("platform")
        quantity = task.get("quantity")
        if platform and quantity:
            print(f"  Generating {quantity} post(s) for {platform.capitalize()}...")
            posts = generate_social_posts(summary, platform, quantity)
            generated_posts[platform] = posts
    print("✅ All posts generated successfully.")

    # 5. Return the final results
    final_result = {
        "plan": plan,
        "summary": summary,
        "image_paths": image_paths,
        "generated_posts": generated_posts
    }
    
    print("\n🤖 Agent workflow finished!")
    return final_result