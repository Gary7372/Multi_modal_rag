import os
import json
import re
import fitz  # PyMuPDF
import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter


class PDFExtractor:
    def __init__(self, pdf_path, tables_folder_path):
        """
        Initialize with PDF path and the folder containing extracted CSV tables.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file {pdf_path} does not exist.")

        self.doc = fitz.open(pdf_path)
        self.tables_folder = tables_folder_path

        # Text splitter configuration (ONLY for PDF text)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,  # Adjust as needed for narrative text
            chunk_overlap=100,
            separators=["\n\n", "\n", " ", ""]
        )

    def extract_text_chunks(self):
        chunks = []
        print("Extracting text from PDF...")

        for page_num in range(len(self.doc)):
            page = self.doc[page_num]
            text = page.get_text()

            if text.strip():
                # Clean basic artifacts from PDF text
                text = text.replace('_x000D_', ' ')

                # Split narrative text into smaller chunks
                split_chunks = self.text_splitter.split_text(text)

                for i, chunk in enumerate(split_chunks):
                    chunks.append({
                        'type': 'text',
                        'content': chunk,
                        'page': page_num + 1,
                        'source': f'PDF Page {page_num + 1}'
                    })
        return chunks

    def extract_tables(self):
        chunks = []

        if not os.path.exists(self.tables_folder):
            print(f"Warning: Table folder '{self.tables_folder}' does not exist.")
            return chunks

        print(f"Loading tables from folder: {self.tables_folder}...")

        # Get all CSV files
        files = [f for f in os.listdir(self.tables_folder) if f.endswith('.csv')]

        for filename in files:
            file_path = os.path.join(self.tables_folder, filename)

            try:
                # 1. Read the CSV file
                df = pd.read_csv(file_path)

                # --- CLEANING ---
                # Remove '_x000D_' artifacts
                df.columns = df.columns.str.replace('_x000D_', ' ', regex=False)
                df = df.replace(r'_x000D_', ' ', regex=True)

                # Handle empty cells (replace NaN with empty string for cleaner output)
                df = df.fillna('')

                # 2. Convert ENTIRE table to a single string (One Chunk)
                # We do NOT use the text_splitter here.
                table_content = df.to_csv(index=False, sep=',')

                # 3. Extract Page Number
                page_num = 0
                match = re.search(r'Page_(\d+)', filename)
                if match:
                    page_num = int(match.group(1))
                else:
                    # Fallback for filenames like "3.csv"
                    match_fallback = re.search(r'(\d+)', filename)
                    if match_fallback:
                        page_num = int(match_fallback.group(1))

                # 4. Create the Chunk (One file = One chunk)
                chunks.append({
                    'type': 'table',
                    'content': table_content,  # The whole CSV string
                    'page': page_num,
                    'source': filename
                })

            except Exception as e:
                print(f"Error processing {filename}: {e}")

        return chunks

    def extract_all_content(self):
        content = []
        # 1. Get narrative text (split into chunks)
        content.extend(self.extract_text_chunks())
        # 2. Get tables (one chunk per table)
        content.extend(self.extract_tables())
        return content

    def save_content(self, content, output_file="extracted_content.json"):
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(content, f, ensure_ascii=False, indent=4)
        print(f"Saved {len(content)} items to {output_file}")


# ------------------- USAGE -------------------
if __name__ == "__main__":
    # --- UPDATE YOUR PATHS HERE ---
    pdf_path = "Data/qatar_test_doc.pdf"
    tables_folder = "output/tables"  # Folder containing Page_X.csv files

    try:
        extractor = PDFExtractor(pdf_path, tables_folder)

        all_content = extractor.extract_all_content()
        print(f"Total extracted items: {len(all_content)}")

        # Result is a JSON list where each table is a single item
        extractor.save_content(all_content, output_file="final_rag_data.json")

    except Exception as e:
        print(f"Critical Error: {e}")