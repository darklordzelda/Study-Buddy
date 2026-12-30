import json
from datetime import date
from pathlib import Path

from openai import OpenAI
import streamlit as st
import pymupdf

# The upload materials are stored in the "materials" folder, which is created if it doesn't exist.
FOLDER = Path(__file__).parent / "materials"
FOLDER.mkdir(exist_ok=True)

# The mistake bank sits in the same folder as this file.
BANK = Path(__file__).parent / "mistake_bank.md"

# PART 1: ask the real model.
MODEL = "qwen3.8:27b"

client = OpenAI(
    base_url="https://soclaas-api.comp.nus.edu.sg/v1",
    api_key=st.secrets["SOCLAAS_API_KEY"], 
) 

RULES = """
You are my study assistant. 
Answer within the scope of the course that my material indicates.

Each page of the material starts with a label like [file.pdf, page 3].

If the material covers the answer:
    "source" is that page's label, and "quote" is copied exactly from that page.
If it does not:
    "source" is "Not in the uploaded material" and "quote" is "".

Never invent a page number or answer. If you are unsure, say so.

Reply with one JSON object only, with exactly these four text values:
{"topic": "...", "answer": "...", "quote": "...", "source": "..."}"""

BOXES = ["topic", "answer", "quote", "source"]

@st.cache_data
def read_pdf(name, data):
    parts = []
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        for number, page in enumerate(doc, start=1):
            parts.append(f"[{name}, page {number}]\n{page.get_text()}")
    return "\n\n".join(parts)

def ask_model(question, materials):
    # Step 1: send the request and receive the reply
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"Course material:\n{materials}\n\nQuestion: {question}"},
        ],
    )
    choice = reply.choices[0]

    # Step 2: check it finished
    if choice.finish_reason != "stop":
        st.error("The answer was incomplete. Please try again.")
        st.stop()

    # Step 3: get the text, from the first { to the last }
    text = choice.message.content or ""
    text = text[text.find("{") : text.rfind("}") + 1]
    # the text block thing is no longer used, why?

    # Step 4: turn it into a dictionary, and check every box is there
    try:
        result = json.loads(text, strict=False)
        return {box: result[box] for box in BOXES}  
        # Inside { }, the colon separates the label from its content.
        # For each box, make an entry with 'this label : this content.'
    except (ValueError, KeyError):
        st.error("The model did not follow the format. Please try again.")
        st.code(choice.message.content)   # new: shows the raw reply
        st.stop()

# PART 2: add one entry to the end of the mistake bank.
def save_mistake(question, result, note):
    entry = f"""
## {result["topic"]} ({date.today()})

**Question:** {question}

**Answer:** {result["answer"]}

**Source:** {result["source"]}

**Quote:** "{result["quote"]}"

**My note:** {note or "-"}

---
"""
    with open(BANK, "a", encoding="utf-8") as file:  # "a" = append, keeps old entries
        file.write(entry)


# PART 3: the web page.
st.title("Study Buddy")
question = st.text_area("Your question")

files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
for file in files:
    (FOLDER / Path(file.name).name).write_bytes(file.getvalue())

chosen = st.multiselect("Lectures", sorted(FOLDER.glob("*.pdf")), format_func=lambda p: p.name)

if st.button("Ask", disabled=not chosen) and question.strip():
    materials = "\n\n".join(read_pdf(p.name, p.read_bytes()) for p in chosen)

    # Streamlit reruns this whole file on every click,
    # so anything we want to keep must go in session_state.
    st.session_state.question = question 
    st.session_state.result = ask_model(question, materials)
    st.session_state.saved = False
    st.session_state.note = ""

if "result" in st.session_state:
    result = st.session_state.result
    st.subheader(result["topic"])
    st.write(result["answer"])
    st.info(f'{result["source"]}: "{result["quote"]}"')

    note = st.text_input("What did I get wrong? (optional)", key="note")
    if st.button("Save to mistake bank", disabled=st.session_state.saved):
        save_mistake(st.session_state.question, result, note)
        st.session_state.saved = True
        st.rerun()
    if st.session_state.saved:
        st.success("Saved to mistake_bank.md")