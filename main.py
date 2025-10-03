import streamlit as st
from orchestrator import run_agent_workflow

# --- Page Configuration ---
st.set_page_config(
    page_title="Social Media Agent 🤖",
    page_icon="🤖",
    layout="wide"
)

# --- Page Title and Description ---
st.title("AI-Powered Social Media Agent 🤖")
st.markdown("""
Welcome to your intelligent social media content generator! 
Provide a source (like a URL or a path to a PDF) and a command, and the agent will handle the rest.
""")

# --- User Input ---
st.header("1. Give Your Command")
user_command = st.text_area(
    "Enter the source and your content requirements here:",
    height=100,
    placeholder="e.g., Analyze 'https://blog.google/technology/ai/google-gemini-ai/' and create 2 tweets and 1 LinkedIn post about Gemini AI."
)

# --- Agent Execution ---
if st.button("✨ Generate Content", type="primary"):
    if user_command:
        with st.spinner("🤖 The agent is thinking... This may take a moment."):
            try:
                # Run the main workflow from the orchestrator
                results = run_agent_workflow(user_command)

                st.session_state['results'] = results # Save results to session state
            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please enter a command before generating content.")

# --- Display Results ---
if 'results' in st.session_state:
    results = st.session_state['results']

    if "error" in results:
        st.error(f"The agent encountered an error: {results['error']}")
    else:
        st.header("2. Review and Approve Content")
        st.success("Content generated successfully!")

        # Display the summary in an expandable section
        with st.expander("Show Agent's Summary"):
            st.write(results.get("summary", "No summary was generated."))
        
        # Display the generated posts
        generated_posts = results.get("generated_posts", {})
        for platform, posts in generated_posts.items():
            st.subheader(f"Posts for {platform.capitalize()}", divider="rainbow")
            for i, post in enumerate(posts):
                st.text_area(f"Post {i+1}", post, height=150)
                st.button(f"Approve & Post to {platform.capitalize()}", key=f"{platform}_{i}")

        # Display any found images
        image_paths = results.get("image_paths", [])
        if image_paths:
            st.subheader("Suggested Images")
            cols = st.columns(5) # Create 5 columns
            for i, image_path in enumerate(image_paths[:5]): # Show up to 5 images
                with cols[i % 5]:
                    st.image(image_path, caption=f"Image {i+1}", use_column_width=True)