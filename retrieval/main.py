import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import AzureOpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import AzureOpenAI

# Load environment variables from .env in root directory
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

# Set up embeddings
embeddings = AzureOpenAIEmbeddings(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
    model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "text-embedding-3-small")
)

# Connect to Qdrant vector store
vector_db = QdrantVectorStore.from_existing_collection(
    url=os.getenv("QDRANT_URL", "http://vector-db:6333"),
    collection_name=os.getenv("QDRANT_COLLECTION", "rag_documents"),
    embedding=embeddings,
)


# Start interactive loop for user queries
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"), 
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
)

def retrieve_answer(user_query: str) -> str:
    """
    Retrieve relevant context from Qdrant and get LLM answer for the user query.
    """
    # returns the relevant chunks from the vector database
    search_results = vector_db.similarity_search(query=user_query)

    context = '\n\n\n'.join([
        f"Page: {doc.metadata.get('page_label', '')}\nContent: {doc.page_content}\nSource: {doc.metadata.get('source', '')}"
        for doc in search_results
    ])

    SYSTEM_PROMPT = f"""
    You are a helpful AI assistant.
    Your only source of truth is the context retrieved from PDF files, which includes page_contents and their page_number
    Answer only from the provided context.
    If the answer cannot be found in the given context, say: "The information is not available in the provided context."
    Always include the relevant page number(s) and the source pdf in your response so the user can navigate the document.
    Be concise and clear.
    Format:
    Answer → based only on retrieved context.
    Reference → mention the page number(s) and the source where the user can find more details.

        Context:
        {context}
    """

    response = client.chat.completions.create(
        model=os.getenv("AZURE_OPENAI_CHAT_MODEL", "gpt-4.1"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ]
    )

    return response.choices[0].message.content

def process_user_query() :
    while True:
        user_query = input("👤 Ask something (type 'exit' to quit): ")
        if user_query.strip().lower() == "exit":
            print("Exiting chat.")
            break
        answer = retrieve_answer(user_query)
        print(f"\n🤖 : {answer}")

if __name__ == "__main__":
    process_user_query()