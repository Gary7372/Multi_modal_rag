from typing import List
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from config import get_groq_llm

llm = get_groq_llm(temperature=0.1)


def summarize_table_chunk(table_content: str) -> str:
    """
    Uses LLM to convert raw table text/CSV/JSON representation into
    natural language sentences.
    """
    prompt = f"""
You are an expert in interpreting tables in json format. 

Your task:
Write one clear, natural, and complete English sentence for each cell in the table. In each sentence, combine the following elements:

The row label (e.g., a pharmacokinetic parameter such as Cmax, Tmax, AUC₀–∞, etc.).

The full column header, including all header levels (e.g., Treatment A – Day 1 – Mean).

The cell value, exactly as shown (preserve all numeric precision).

The unit, but only if it is explicitly present in the data.

Style and rules:
Write one sentence per cell, no exceptions.

Make each sentence natural-sounding, clear, and scientifically accurate.

Do not summarize, interpret, or compare data—just describe the value as a standalone fact.

If a unit is present, include it exactly as written.

If no unit is provided, omit it without assuming or adding one.

Always include full context from the column headers in each sentence.

Example:
If the value is 15.8 ng/mL under column Treatment A – Day 1 – Mean for the row Cmax, write:

The Cmax under Treatment A on Day 1 (Mean) was 15.8 ng/mL.

If the value is 5.2 with no unit:

The Cmax under Treatment A on Day 1 (Mean) was 5.2.

Also keep the source of the table

Now, using the table below, write one sentence for every cell, following these rules:
Table:

{table_content}

Output the narrative only.
"""

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content.strip()


def run_table_interpreter_agent(documents: List[Document]) -> List[Document]:
    updated_docs = []

    for doc in documents:
        # Check metadata for the type (based on your JSON structure)
        doc_type = doc.metadata.get("type", "text")

        if doc_type == "table":
            print(f"Processing table from Source: {doc.metadata.get('source', 'unknown')}")

            original_content = doc.page_content
            # Convert table to sentences
            interpreted_content = summarize_table_chunk(original_content)

            # Update content and mark as processed
            doc.page_content = f"__TABLE_SUMMARY_START__\n{interpreted_content}\n__TABLE_SUMMARY_END__"
            doc.metadata["table_processed"] = True
        else:
            # Leave text chunks alone
            doc.metadata["table_processed"] = False

        updated_docs.append(doc)

    return updated_docs