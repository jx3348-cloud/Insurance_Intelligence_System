
from pathlib import Path
import hashlib
import re
import pandas as pd

from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data_lake" / "raw"
PROCESSED_DIR = BASE_DIR / "data_lake" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Calculate file hash for change detection
def calculate_hash(file_path):
    return hashlib.sha256(
        file_path.read_bytes()
    ).hexdigest()


# Clean extracted text
def clean_text(text):
    text = text.replace("\x00", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# Extract text from PDF or TXT
def extract_text(file_path):

    if file_path.suffix.lower() == ".pdf":

        reader = PdfReader(file_path)

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif file_path.suffix.lower() == ".txt":

        text = file_path.read_text(
            encoding="utf-8-sig"
        )

    else:
        raise ValueError("Unsupported file type")

    return clean_text(text)


# Split documents into smaller text chunks
def split_text(text, chunk_size=200):

    words = text.split()

    return [
        " ".join(words[i:i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]


# Scan source documents
def scan_documents():

    return sorted([
        file for file in RAW_DIR.rglob("*")
        if file.is_file()
        and file.suffix.lower() in [".pdf", ".txt"]
    ])


# Process all source documents
def process_documents():

    records = []

    for file in scan_documents():

        print("Processing:", file.name)

        text = extract_text(file)

        if not text:
            raise ValueError(
                f"No extractable text: {file.name}"
            )

        file_hash = calculate_hash(file)
        chunks = split_text(text)

        for index, chunk in enumerate(chunks):

            records.append({
                "document_name": file.name,
                "document_path": file.relative_to(
                    RAW_DIR
                ).as_posix(),
                "file_hash": file_hash,
                "chunk_id": index + 1,
                "text": chunk
            })

    df = pd.DataFrame(
        records,
        columns=[
            "document_name",
            "document_path",
            "file_hash",
            "chunk_id",
            "text"
        ]
    )

    output_path = (
        PROCESSED_DIR / "processed_documents.csv"
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("Total documents:", len(scan_documents()))
    print("Total text chunks:", len(df))
    print("Output:", output_path)

    return df


if __name__ == "__main__":

    print("===== DOCUMENT PROCESSING =====")

    process_documents()

    print("\nDocument processing completed!")
