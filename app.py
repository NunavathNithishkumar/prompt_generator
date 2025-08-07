import streamlit as st
import google.generativeai as genai
from docx import Document
import io

# --- Set up page ---
st.set_page_config(page_title="AI Calling Agent Prompt Generator", layout="centered")

# --- Gemini API Configuration ---
genai.configure(api_key="AIzaSyDP4tWvHK_YvXGvWvGmtxApjsY8Lo5UhAs")
model = genai.GenerativeModel(model_name="models/gemini-1.5-flash")

st.title("📞 AI Calling Agent Prompt Generator")
st.markdown("Upload your **script (.docx)** and up to **10 audio recordings (.mp3)** to generate an optimized AI prompt.")

# --- File Uploads ---
script_file = st.file_uploader("📄 Upload Script (.docx)", type=["docx"])
audio_files = st.file_uploader("🎧 Upload up to 10 Call Recordings (.mp3)", type=["mp3"], accept_multiple_files=True)

generate_btn = st.button("🚀 Generate Refined AI Prompt")

# --- Helper function to read .docx file ---
def read_docx(file) -> str:
    doc = Document(io.BytesIO(file.read()))
    full_text = [para.text for para in doc.paragraphs]
    return "\n".join(full_text)

if generate_btn:
    if not script_file or not audio_files:
        st.warning("Please upload both a script and at least one audio file.")
    else:
        with st.spinner("📄 Reading script..."):
            call_script = read_docx(script_file)

        transcripts = []

        with st.spinner("🔍 Transcribing audio files..."):
            for file in audio_files[:10]:
                try:
                    audio_data = file.read()
                    response = model.generate_content([
                        {"role": "user", "parts": [
                            {"text": "Generate a full transcript of this audio."},
                            {"inline_data": {"mime_type": "audio/mp3", "data": audio_data}}
                        ]}
                    ])
                    transcripts.append(response.text)
                except Exception as e:
                    st.error(f"❌ Failed to process {file.name}: {e}")

        if transcripts:
            transcript_block = "\n---\n".join(transcripts)

            final_prompt = f"""
You are an expert prompt engineer for AI calling agents.
Below is the planned script for how the calls should ideally go:
===
{call_script}
===

Now, here are real transcripts from actual customer calls:
===
{transcript_block}
===

Based on this:
1. Analyze the key patterns and variations in real-life calls.
2. Compare them with the intended call flow.
3. Suggest a refined, robust prompt for the AI calling agent that handles real-world user behavior, common interruptions, objections, and varying responses.
4. Ensure the prompt encourages a natural, human-like tone and covers important decision points like qualification, verification, interest check, and summary capturing.

Output only the refined prompt. Avoid explanations.
"""
            with st.spinner("🤖 Generating refined AI agent prompt..."):
                try:
                    refined_prompt = model.generate_content(final_prompt)
                    st.success("✅ Refined Prompt Generated")
                    st.subheader("🧠 Refined AI Agent Prompt:")
                    st.code(refined_prompt.text, language="markdown")
                except Exception as e:
                    st.error(f"❌ Failed to generate final prompt: {e}")
        else:
            st.error("No transcripts generated.")
