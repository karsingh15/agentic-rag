import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import AzureOpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

# Load environment variables from .env in root directory
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

# Create the embeddings for the chunks
embeddings = AzureOpenAIEmbeddings(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
    model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "text-embedding-3-small")
)

def indexing_func():
	# List all PDF files in documents folder
	documents_dir = Path(__file__).parent.parent / "documents"
	pdf_files = list(documents_dir.glob("*.pdf"))
	print(f"Found {len(pdf_files)} PDF files.")

	for pdf_path in pdf_files:
		print(f"Loading {pdf_path}")
		loader = PyPDFLoader(file_path=pdf_path)
		docs = loader.load()
		print(f"Loaded {len(docs)} docs from {pdf_path}")

		# Split into chunks
		text_splitter = RecursiveCharacterTextSplitter(
			chunk_size=1000,
			chunk_overlap=500,
			separators=[
				"\n\n",
				"\n",
				" ",
				".",
				",",
				"\u200b",  # Zero-width space
				"\uff0c",  # Fullwidth comma
				"\u3001",  # Ideographic comma
				"\uff0e",  # Fullwidth full stop
				"\u3002",  # Ideographic full stop
				"",
			],
		)
		chunks = text_splitter.split_documents(documents=docs)
		print(f"Split into {len(chunks)} chunks.")

		# Store the embeddings into the vector database (langchain will create collection if needed)
		QdrantVectorStore.from_documents(
			documents=chunks,
			embedding=embeddings,
			url=os.getenv("QDRANT_URL", "http://vector-db:6333"),
			collection_name=os.getenv("QDRANT_COLLECTION", "rag_documents")
		)

	print("Indexing of Documents Done...")


if __name__ == "__main__":
    indexing_func()
