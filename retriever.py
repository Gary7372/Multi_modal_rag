from langchain_community.vectorstores import FAISS

from langchain_community.embeddings import HuggingFaceEmbeddings
import os

def get_retriever():
    # Note: Ensure AWS credentials are set if using Bedrock for Embeddings
    embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

    db_path = "faiss_db" # Point this to your existing vectorstore folder

    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Vectorstore not found at {db_path}")

    vectorstore = FAISS.load_local(
        db_path,
        embeddings,
        allow_dangerous_deserialization=True
    )

    # Return the retriever object
    return vectorstore.as_retriever(search_kwargs={"k":10 })