========================================================================
MULTI-DIMENSIONAL RAG (TEXT, TABLES, & GRAPHS)
========================================================================

This application is a Retrieval-Augmented Generation (RAG) system designed
to handle complex documents containing mixed modalities: standard text,
data tables, and pre-interpreted graphs.

It uses LangGraph to orchestrate a workflow that dynamically processes
specific content types (like interpreting raw table rows) before
generating a final answer using Groq (Llama-3).

------------------------------------------------------------------------
FEATURES
------------------------------------------------------------------------
* Multi-Modal Retrieval: Fetches content from a FAISS vector store
  containing Text, Tables, and Graphs.
* Intelligent Table Parsing: Detects Table chunks and uses an LLM agent
  to convert raw row data into natural language summaries on the fly.
* Graph Support: Recognizes pre-interpreted graph descriptions stored
  in the vector database.
* Fast Inference: Powered by Groq API for near-instant LLM responses.
* Local Embeddings: Uses Sentence Transformers (all-MiniLM-L6-v2) via
  Hugging Face, removing the need for paid embedding APIs.
* Transparent UI: A Streamlit interface that shows exactly what was
  retrieved, how it was processed, and source citations.

------------------------------------------------------------------------
TECH STACK
------------------------------------------------------------------------
* Frontend: Streamlit
* LLM: Groq (meta-llama/llama-4-scout-17b-16e-instruct)
* Orchestration: LangChain + LangGraph
* Embeddings: Sentence Transformers (Hugging Face)
* Vector Store: FAISS (CPU)

------------------------------------------------------------------------
PROJECT STRUCTURE
------------------------------------------------------------------------
/project-root
  |-- app.py                  # Main Streamlit application
  |-- adobe_ocr.py            # Table extraction through Adobe OCR
  |-- creating_embeddings_and_vector_storage.py             # Vectorization and storage
  |-- final_rag_data.json     # Structured extracted data
  |-- graph_builder.py        # LangGraph workflow definition
  |-- retriever.py            # FAISS vector store retrieval logic
  |-- table_interpreter.py    # LLM Agent to interpret table chunks
  |-- generator.py            # Final Answer Generator (RAG)
  |-- config.py               # Configuration for Groq LLM
  |-- requirements.txt        # Python dependencies
  |-- renaming_tables.py      # Renaming extracted tables respective of page number
  |-- render_images.py        # Rendering pages of PDF as images
  |-- .env                    # API keys
  |-- faiss_db_text/          # Folder containing your FAISS index files
  |-- Data/                   # Raw data
  |-- output/                 # Extracted tables in csv format
  |-- pages_with_images/      # Rendered images

------------------------------------------------------------------------
PREREQUISITES
------------------------------------------------------------------------
1. You must have a Groq API Key (https://console.groq.com) - For minimal working prototype
2. You must have Adobe PDF services credentials (https://developer.adobe.com) - For fully working pipeline
3. You must have your FAISS vector store folder named 'faiss_db'
   in the root directory.

------------------------------------------------------------------------
OPTION 1: RUNNING LOCALLY (PYTHON)
------------------------------------------------------------------------

1. Create a virtual environment:
   Windows: python -m venv .venv && .venv\Scripts\activate
   Mac/Linux: python3 -m venv .venv && source .venv/bin/activate

2. Install dependencies:
   pip install -r requirements.txt

3. Create a .env file:
   Create a file named .env and add:
   GROQ_API_KEY=gsk_your_api_key_here

4. Run the app:
   streamlit run app.py

   Access at: http://localhost:8501



****RAG PIPELINE ARCHITECTURE DOCUMENTATION****

--------------------------------------------------------------------------------
PHASE 1: INGESTION & STORAGE (OFFLINE PROCESSING)
--------------------------------------------------------------------------------

1. TEXT PROCESSING
   - Tool: PyMuPDF
   - Input: Raw PDF documents
   - Process: Extract text content
   - Chunking Strategy:
     * Chunk Length: 500 tokens/characters
     * Overlap: 50 tokens/characters

2. TABLE PROCESSING
   - Tool: Adobe OCR
   - Process:
     * Extract tables from PDF to XLSX format
     * Convert XLSX files to CSV format
   - Metadata: CSV files renamed to match the source page number

3. GRAPH & IMAGE PROCESSING
   - Extraction: Extract the entire PDF page containing the image/graph
   - Process: Send page image to Groq LLM (Vision)
   - Transformation: Translate visual data into descriptive text sentences
   - Metadata: Image name attached as metadata

4. VECTOR STORAGE
   - Storage: FAISS Vector Store
   - Action: Store all processed outputs (Text chunks, CSV data, Graph descriptions)

--------------------------------------------------------------------------------
PHASE 2: RETRIEVAL & GENERATION (RUNTIME)
--------------------------------------------------------------------------------

1. RETRIEVER NODE
   - Model: all-MiniLM-L6-v2
   - Action: Search local FAISS index based on user query

2. TABLE INTERPRETER NODE
   - Logic: Iterate through retrieved documents
   - Condition A (Type = "Table"): Send CSV content to Groq to convert rows into natural language text
   - Condition B (Type = "Text" or "Graph"): Pass content through unchanged (Graphs are already text-converted from Phase 1)

3. GENERATOR NODE
   - Input: Aggregated processed documents (Text + Table Narrations + Graph Descriptions)
   - Action: Generate final answer with citations