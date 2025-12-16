import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai

# --- UI HEADER ---
st.set_page_config(page_title="VidScriptAI", page_icon="⚙️")
st.title("⚙️ VidScriptAI")

# --- SIDEBAR (Features) ---
with st.sidebar:
    st.header("Step 1: Choose Output")
    # This creates a dropdown menu
    option = st.selectbox(
        "What should I generate?",
        ("Clean & Punctuated Transcript", "High-Impact LinkedIn Post", "Bullet Point Summary", "Deep-Dive Article")
    )
    st.markdown("---")
    st.write("Current Style: **" + option + "**")

# --- THE INPUT ---
video_url = st.text_input("Enter YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...")

# --- THE PROMPT ENGINE (The Logic) ---
# We map the user's choice to a specific AI instruction
prompts = {
    "Clean & Punctuated Transcript": "The following text is a raw YouTube transcript. Please do NOT summarize it. Instead, fix the spelling errors, add proper punctuation (periods, commas, capitalization), and break it into logical paragraphs while keeping the original meaning verbatim.",
    "High-Impact LinkedIn Post": "Turn this transcript into a high-impact LinkedIn post with emojis and clear headings.",
    "Bullet Point Summary": "Summarize this transcript into a clear, concise bullet-point list of the key takeaways. Use bold text for main points.",
    "Deep-Dive Article": "Rewrite this transcript into a professional, structured educational article with an introduction, subheadings, and a conclusion."
}

# --- THE ACTION ---
if st.button("Generate Result"):
    if not video_url:
        st.error("Please provide a Video URL!")
    else:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
            video_id = video_url.split("v=")[-1]
            
            with st.spinner(f"Creating your {option}..."):
                # 1. Fetch
                transcript = YouTubeTranscriptApi().fetch(video_id, languages=['en'])
                full_script = " ".join([s.text for s in transcript])
                
                # 2. AI Processing
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('models/gemini-2.5-flash')
                
                # We grab the specific prompt based on what the user picked in the sidebar
                chosen_instruction = prompts[option]
                final_prompt = f"{chosen_instruction} Here is the transcript: {full_script}"
                
                response = model.generate_content(final_prompt)
                
                # --- DISPLAY ---
                st.success("Done!")
                st.markdown(f"### Result: {option}")
                st.write(response.text)
                
        except Exception as e:
            st.error(f"Error: {e}")