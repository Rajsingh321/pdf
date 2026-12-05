import streamlit as st
import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
import base64

st.set_page_config(
    page_title="My PDF AI Assistant",  # Browser tab title
    page_icon="logo.png",  # Browser tab favicon (or use an emoji like "📄")
    layout="wide",
)


def get_base64_image(image_path: str) -> str:
  with open(image_path, "rb") as f:
    return base64.b64encode(f.read()).decode()


logo_b64 = get_base64_image("logo.png")

st.markdown(
    f"""
    <div style="display: flex; justify-content: center; align-items: center; margin-top: 0.25rem; margin-bottom: 0.5rem;">
        <img
            src="data:image/png;base64,{logo_b64}"
            alt="Logo"
            style="width: clamp(110px, 22vw, 180px); height: clamp(110px, 22vw, 180px); object-fit: cover; border-radius: 12px;"
        />
    </div>
    <h1 style="text-align: center; margin-top: 0;">My PDF AI Assistant</h1>
    """,
    unsafe_allow_html=True,
)



uploaded_file = st.file_uploader("Upload your PDF file", type=["pdf"])

if uploaded_file:
    with open("uploaded.pdf", "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.success("✅ PDF uploaded successfully!")

    loader = PyPDFLoader("uploaded.pdf")
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=200)
    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = Chroma.from_documents(chunks, embedding=embeddings)
    retriever = db.as_retriever(search_kwargs={"k": 4})

    llm = ChatGroq(
        groq_api_key=os.environ["GROQ_API_KEY"],
        model="openai/gpt-oss-20b",
        temperature=0,
        max_tokens=512
    )

    st.subheader("🔎 Ask a Question about the Your PDF")
    query = st.text_input("Enter your question:")

    if query:
        docs = retriever.invoke(query)
        context = " ".join([doc.page_content for doc in docs])

        prompt = f"""
        You are a helpful assistant. 
        Question: {query}
        Context: {context}
        Answer shortly and clearly:
        """

        with st.spinner("Thinking..."):
            response = llm.invoke(prompt)

        st.success("✅ Answer:")
        st.write(response.content.strip())
