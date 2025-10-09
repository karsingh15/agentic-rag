

from langchain_openai import AzureOpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import AzureOpenAI
from config.settings import settings

def get_embeddings():
    return AzureOpenAIEmbeddings(
        api_key=settings.AZURE_OPENAI_API_KEY,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        model=settings.AZURE_OPENAI_DEPLOYMENT
    )

def get_vector_db(embeddings):
    return QdrantVectorStore.from_existing_collection(
        url=settings.QDRANT_URL,
        collection_name=settings.QDRANT_COLLECTION,
        embedding=embeddings,
    )

def get_azure_client():
    return AzureOpenAI(
        api_key=settings.AZURE_OPENAI_API_KEY,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_version=settings.AZURE_OPENAI_API_VERSION
    )

def retrieve_answer(user_query: str) -> str:
    """
    Retrieve relevant context from Qdrant and get LLM answer for the user query.
    """
    embeddings = get_embeddings()
    vector_db = get_vector_db(embeddings)
    client = get_azure_client()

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
        model=settings.AZURE_OPENAI_CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ]
    )

    return response.choices[0].message.content
