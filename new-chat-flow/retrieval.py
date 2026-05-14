from promptflow.core import tool  # ✅ fix deprecation
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from promptflow.connections import CognitiveSearchConnection

@tool
def retrieve_documents(
    query,
    search_connection: CognitiveSearchConnection,
    index_name: str,
    top_k: int = 3
) -> str:
    """
    Retrieve documents from Azure AI Search based on the user query.
    """

    # ✅ Normalize query (important fix)
    if isinstance(query, list):
        # Usually chat flows send a list → take latest message
        query = query[-1] if query else ""

    if not isinstance(query, str):
        query = str(query)

    query = query.strip()

    if not query:
        return ""

    try:
        search_client = SearchClient(
            endpoint=search_connection.api_base,
            index_name=index_name,
            credential=AzureKeyCredential(search_connection.api_key)
        )

        results = search_client.search(search_text=query, top=top_k)

        docs = []
        for result in results:
            content = result.get('content') or result.get('text') or str(result)
            source = result.get('sourcepage') or result.get('title') or ""

            if source:
                docs.append(f"Source: {source}\nContent: {content}")
            else:
                docs.append(content)

        return "\n\n".join(docs)

    except Exception as e:
        return f"Error retrieving documents: {str(e)}"
