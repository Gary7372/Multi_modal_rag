import json
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings

# ------------------------
# 1. Load JSON
# ------------------------
with open("final_rag_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Convert JSON items → LangChain Documents
docs = []
for item in data:
    text = item["content"]
    metadata = {k: item[k] for k in item if k != "content"}
    docs.append(Document(page_content=text, metadata=metadata))

# ------------------------
# 2. Embedding model
# ------------------------
embed_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ------------------------
# 3. Create FAISS vectorstore (stores vectors + metadata)
# ------------------------
vectorstore = FAISS.from_documents(docs, embed_model)

# ------------------------
# 4. Save FAISS index + metadata
# ------------------------
vectorstore.save_local("faiss_db")

print("FAISS store saved to: faiss_db")