from typing import List, Tuple
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from config import get_groq_llm

llm = get_groq_llm(temperature=0.3)


def generate_answer(query: str, documents: List[Document]) -> Tuple[str, str]:
    # format documents with explicit source tags for the LLM to reference
    context_text = ""
    for doc in documents:
        source = doc.metadata.get('source', 'Unknown')
        page = doc.metadata.get('page', '?')
        content = doc.page_content.strip()

        context_text += f"""
        <document>
        <meta>Source: {source} | Page: {page}</meta>
        <content>
        {content}
        </content>
        </document>
        \n"""

    system_prompt = """
    You are a research assistant. Answer the user's question using ONLY the provided context.

    1. If the answer is found in a document, you MUST cite it using the format:.
    2. If the context contains a converted table summary, treat the data as factual text.
    3. If the context conatins graph information , treat the data as a factual text
    3. If you use multiple pieces of information, cite all relevant sources.
    4. If the answer is not in the context, say "I don't know based on the provided documents.
    5. Mention the source also . Also mention if its a text , table or graph. Justify your answer"
    """

    user_prompt = f"""
    Question: {query}

    Context Documents:
    {context_text}
    """

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    response = llm.invoke(messages)
    return response.content.strip(), user_prompt