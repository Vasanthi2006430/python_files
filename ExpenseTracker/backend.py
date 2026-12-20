from datetime import date
import json
from pathlib import Path
import re

from PyPDF2 import PdfReader

from ai import ask_gemini, is_ai_error


VALID_SOURCES = {"text", "receipt", "tool"}
RAG_FOLDER = Path(__file__).parent / "docs" / "rag"
RAG_DOCUMENTS = [
    ("Expense Policy", "expense_policy.pdf", "pdf"),
    ("Expense FAQ", "expense_faq.md", "faq"),
]


def chunk_text(text: str, size: int = 500, overlap: int = 100) -> list[str]:
    """Split text into overlapping chunks."""
    clean_text = " ".join(text.split())
    if not clean_text:
        return []

    chunks = []
    start = 0
    while start < len(clean_text):
        chunks.append(clean_text[start:start + size])
        start += size - overlap
    return chunks


def index_local_documents() -> None:
    """Read, chunk, and store the two local RAG documents."""
    from db import create_tables, save_document

    create_tables()
    for title, file_name, source_type in RAG_DOCUMENTS:
        file_path = RAG_FOLDER / file_name
        if source_type == "pdf":
            reader = PdfReader(file_path)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            text = file_path.read_text(encoding="utf-8")

        save_document(
            title,
            str(file_path),
            source_type,
            chunk_text(text),
        )


def search_local_documents(question: str, limit: int = 3) -> list[dict]:
    """Return the top keyword-matching document chunks."""
    from db import get_document_chunks

    chunks = get_document_chunks()
    if not chunks:
        index_local_documents()
        chunks = get_document_chunks()

    question_words = set(re.findall(r"[a-z0-9]+", question.lower()))
    scored_chunks = []

    for chunk in chunks:
        chunk_text_lower = chunk["text"].lower()
        chunk_words = set(re.findall(r"[a-z0-9]+", chunk_text_lower))
        overlap = len(question_words & chunk_words)
        exact_phrase = 3 if question.lower().strip() in chunk_text_lower else 0
        scored_chunks.append((overlap + exact_phrase, chunk))

    scored_chunks.sort(key=lambda item: item[0], reverse=True)
    return [chunk for score, chunk in scored_chunks[:limit] if score > 0]


def build_rag_context(question: str) -> str:
    """Build context and source labels from the top three chunks."""
    chunks = search_local_documents(question)
    if not chunks:
        return ""

    return "\n\n".join(
        f"Source: {chunk['title']} (chunk {chunk['chunk_index']})\n{chunk['text']}"
        for chunk in chunks
    )


def chat_with_expensewise(session_id: str, message: str) -> str:
    """Send a chat message and save the user and assistant replies."""
    clean_session_id = session_id.strip()
    cleaned_message = message.strip()

    if not clean_session_id:
        raise ValueError("Session ID cannot be empty.")
    if not cleaned_message:
        raise ValueError("Message cannot be empty.")

    from db import add_chat_message

    add_chat_message(clean_session_id, "user", cleaned_message)
    context = build_rag_context(cleaned_message)
    today_context = f"Today's date: {date.today().isoformat()}"
    if context:
        context = f"{today_context}\n\n{context}"
    else:
        context = today_context
    reply = ask_gemini(cleaned_message, context, create_expense)
    add_chat_message(clean_session_id, "assistant", reply)
    return reply


def load_chat_history(session_id: str) -> list[dict]:
    """Load chat history through the database module."""
    clean_session_id = session_id.strip()
    if not clean_session_id:
        raise ValueError("Session ID cannot be empty.")

    from db import get_chat_history

    return get_chat_history(clean_session_id)


def validate_expense(
    amount: float,
    category: str,
    description: str,
    expense_date: str,
    source: str,
) -> dict:
    """Validate expense fields and return a clean dictionary."""
    try:
        clean_amount = float(amount)
    except (TypeError, ValueError) as error:
        raise ValueError("Amount must be a number.") from error

    if clean_amount <= 0:
        raise ValueError("Amount must be greater than 0.")

    if not isinstance(category, str):
        raise ValueError("Category must be text.")
    clean_category = category.strip()
    if not clean_category or len(clean_category) > 30:
        raise ValueError("Category must be 1 to 30 characters.")

    if not isinstance(description, str):
        raise ValueError("Description must be text.")
    clean_description = description.strip()
    if not clean_description or len(clean_description) > 120:
        raise ValueError("Description must be 1 to 120 characters.")

    try:
        parsed_date = date.fromisoformat(expense_date)
    except (TypeError, ValueError) as error:
        raise ValueError("Expense date must use YYYY-MM-DD.") from error

    if not isinstance(source, str) or source not in VALID_SOURCES:
        raise ValueError("Source must be text, receipt, or tool.")

    return {
        "amount": clean_amount,
        "category": clean_category,
        "description": clean_description,
        "expense_date": parsed_date.isoformat(),
        "source": source,
    }


def create_expense(
    amount: float,
    category: str,
    description: str,
    expense_date: str,
    source: str,
) -> dict:
    """Validate and insert one expense through the database module."""
    try:
        clean_expense = validate_expense(
            amount,
            category,
            description,
            expense_date,
            source,
        )
    except ValueError as error:
        return {"success": False, "error": str(error)}

    from db import add_expense

    expense_id = add_expense(
        clean_expense["amount"],
        clean_expense["category"],
        clean_expense["description"],
        clean_expense["expense_date"],
        clean_expense["source"],
    )
    return {
        "success": True,
        "expense_id": expense_id,
        "message": "Expense created",
    }


def extract_receipt_fields(receipt_bytes: bytes, mime_type: str) -> dict:
    """Ask Gemini to extract editable fields from a receipt image."""
    if mime_type not in {"image/jpeg", "image/png"}:
        return {"success": False, "error": "Upload a JPG or PNG receipt."}
    if not receipt_bytes:
        return {"success": False, "error": "The receipt image is empty."}

    prompt = (
        "Extract this sample receipt into JSON only. Return keys amount, "
        "category, description, and expense_date. Use a positive number for "
        "amount, a short category, a short description, and YYYY-MM-DD date. "
        "If a field is not clear, return an empty string for that field."
    )
    reply = ask_gemini(
        prompt,
        context=f"Today's date: {date.today().isoformat()}",
        image_bytes=receipt_bytes,
        mime_type=mime_type,
    )
    if is_ai_error(reply):
        return {"success": False, "error": reply}

    try:
        clean_reply = reply.strip()
        if clean_reply.startswith("```"):
            clean_reply = clean_reply.split("```")[1]
            if clean_reply.startswith("json"):
                clean_reply = clean_reply[4:]
        fields = json.loads(clean_reply)
        clean_expense = validate_expense(
            fields.get("amount"),
            fields.get("category", ""),
            fields.get("description", ""),
            fields.get("expense_date", ""),
            "receipt",
        )
    except (json.JSONDecodeError, AttributeError, ValueError):
        return {
            "success": False,
            "error": "The receipt could not be read. Edit the fields manually.",
        }

    return {"success": True, "fields": clean_expense}


def get_dashboard_data(month: str) -> dict:
    """Get monthly dashboard data through the database module."""
    try:
        parsed_month = date.fromisoformat(f"{month}-01")
    except (TypeError, ValueError) as error:
        raise ValueError("Month must use YYYY-MM.") from error

    from db import get_monthly_summary

    return get_monthly_summary(parsed_month.strftime("%Y-%m"))
