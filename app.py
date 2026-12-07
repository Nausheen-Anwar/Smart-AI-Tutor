
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Make src folder accessible
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

load_dotenv()

from smart_tutor.document_reader import extract_documents
from smart_tutor.document_manager import (
    save_uploaded_files,
    get_library_documents,
    get_active_documents,
    save_active_documents,
    load_selected_documents,
    delete_document
)
from smart_tutor.crew import SmartTutor


# Page configuration
st.set_page_config(
    page_title="Smart AI Tutor",
    page_icon="🎓",
    layout="wide"
)

# Load external CSS
css_file = ROOT / "style.css"

with open(css_file, encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# Main page heading
st.title("🎓 Smart AI Tutor")
st.caption("Your personal training assistant")


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_context" not in st.session_state:
    st.session_state.document_context = ""

if "active_signature" not in st.session_state:
    st.session_state.active_signature = ""

if "document_errors" not in st.session_state:
    st.session_state.document_errors = []


# Sidebar
with st.sidebar:

    st.header("📚 Training Documents")

    # Upload documents
    uploaded_files = st.file_uploader(
        "Upload training documents",
        type=["pdf", "pptx", "docx", "txt", "xlsx"],
        accept_multiple_files=True
    )

    # Save uploaded files permanently
    if st.button(
        "Save to Library",
        use_container_width=True
    ):

        if uploaded_files:

            try:
                save_uploaded_files(uploaded_files)

                st.success("Documents saved permanently!")

                st.rerun()

            except Exception as error:
                st.error(f"Could not save documents: {error}")

        else:
            st.warning("Please upload documents first.")

    st.divider()

    # Saved Documents
    library = get_library_documents()

    st.subheader("📁 Saved Documents")

    if library:

        for document in library:

            col1, col2 = st.columns([3, 2])

            with col1:
                st.write("📄", document["name"])

            with col2:

                if st.button(
                    "Delete",
                    key=f"delete_{document['id']}"
                ):

                    delete_document(document["id"])

                    st.session_state.messages = []
                    st.session_state.document_context = ""
                    st.session_state.active_signature = ""
                    st.session_state.document_errors = []

                    st.success("Document deleted!")

                    st.rerun()

    else:
        st.info("No documents saved yet.")

    st.divider()

    # Active Documents
    st.subheader("🎯 Active Documents")

    if library:

        document_options = {
            document["id"]: document["name"]
            for document in library
        }

        previous_selection = get_active_documents()

        selected_ids = st.multiselect(
            "Select documents for your tutor",
            options=list(document_options.keys()),
            default=previous_selection,
            format_func=lambda x: document_options[x],
            key="active_document_selector"
        )

        save_active_documents(selected_ids)

        st.caption(
            f"{len(selected_ids)} document(s) selected"
        )

    else:
        selected_ids = []

    st.divider()

    # Clear Chat
    if st.button(
        "Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# Process only active documents
current_signature = "|".join(sorted(selected_ids))

if current_signature != st.session_state.active_signature:

    st.session_state.messages = []
    st.session_state.document_context = ""

    st.session_state.active_signature = current_signature

    st.session_state.document_errors = []

    if selected_ids:

        with st.spinner("Reading active documents..."):

            try:

                active_files = load_selected_documents(
                    selected_ids
                )

                document_text, errors = extract_documents(
                    active_files
                )

                st.session_state.document_context = document_text

                st.session_state.document_errors = errors

            except Exception as error:

                st.error(
                    f"Document processing failed: {error}"
                )


# Display document errors
for error in st.session_state.document_errors:
    st.warning(error)


# Main tutor section
st.header("💬 Ask Your Tutor")


if not selected_ids:

    st.info(
        "Please select at least one active document "
        "from the sidebar to start learning."
    )

elif not st.session_state.document_context.strip():

    st.warning(
        "No readable text was found in your active documents."
    )

else:

    st.success(
        f"Your tutor is ready! "
        f"Using {len(selected_ids)} active document(s)."
    )

    # Display previous chat messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # Student question
    question = st.chat_input(
        "Ask something about your training material..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Your tutor is preparing an answer..."
            ):

                try:

                    tutor = SmartTutor()

                    result = tutor.crew().kickoff(
                        inputs={
                            "document_context": (
                                st.session_state.document_context
                            ),
                            "question": question
                        }
                    )

                    answer = result.raw

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:

                    st.error(
                        f"Something went wrong: {error}"
                    )
