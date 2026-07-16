from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.schemas import ChatQueryRequest, ChatQueryResponse
from app.services.rag_indexer import rag_indexer_service
from app.services.llm_client import llm_client_service
from app.services.auth import get_current_user
from app.models.models import User

router = APIRouter(prefix="/api/chat", tags=["RAG Chatbot"])

@router.post("/query", response_model=ChatQueryResponse)
def query_chatbot(
    request: ChatQueryRequest, 
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves relevant context from the Vector Database and generates 
    a specialized career guidance response using RAG.
    """
    query = request.query
    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="Chat query cannot be empty"
        )
        
    try:
        # 1. Query VectorDB for relevant context documents
        search_results = rag_indexer_service.search_similar_documents(query, limit=2)
        
        # 2. Compile context string and track source document titles
        context_parts = []
        source_documents = []
        
        for result in search_results:
            context_parts.append(f"Document: {result['title']}\n{result['content']}")
            source_documents.append(result['title'])
            
        context_string = "\n\n".join(context_parts)
        
        # 3. Request LLM to generate response incorporating retrieved context
        chatbot_response = llm_client_service.chat_with_rag(query, context_string)
        
        return ChatQueryResponse(
            query=query,
            answer=chatbot_response,
            source_documents=source_documents
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while generating chatbot response: {str(e)}"
        )
