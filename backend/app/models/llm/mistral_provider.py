from typing import List, Optional
from mistralai.client import MistralClient
from mistralai.models.chat_completion import ChatMessage
import os
from .base import LLMProvider, ModelConfig

class MistralProvider(LLMProvider):
    """Mistral implementation of LLM provider."""
    
    def __init__(self):
        """Initialize Mistral client."""
        self.api_key = os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY environment variable is not set")
        
        self.client = MistralClient(api_key=self.api_key)
        self.completion_model = ModelConfig.MISTRAL_COMPLETION_MODEL
        self.embedding_model = ModelConfig.MISTRAL_EMBEDDING_MODEL

    def generate_summary(self, text: str, team_context: Optional[str] = None) -> str:
        """Generate a summary using Mistral."""
        system_prompt = ModelConfig.TEAM_PROMPTS.get(
            team_context,
            "Summarize the following RBI circular text, highlighting key points and requirements."
        )
        
        try:
            messages = [
                ChatMessage(role="system", content=system_prompt),
                ChatMessage(role="user", content=f"Please summarize this RBI circular text:\n\n{text}")
            ]
            
            response = self.client.chat(
                model=self.completion_model,
                messages=messages,
                temperature=0.3,
                max_tokens=1000
            )
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Error generating summary with Mistral: {str(e)}")

    def generate_response(self, query: str, context: List[str]) -> str:
        """Generate a response using Mistral."""
        context_text = "\n\n".join(context)
        prompt = ModelConfig.RAG_PROMPT_TEMPLATE.format(
            context=context_text,
            question=query
        )
        
        try:
            messages = [
                ChatMessage(role="system", content="You are a helpful assistant that answers questions about RBI circulars based on the provided context."),
                ChatMessage(role="user", content=prompt)
            ]
            
            response = self.client.chat(
                model=self.completion_model,
                messages=messages,
                temperature=0.3,
                max_tokens=1000
            )
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Error generating response with Mistral: {str(e)}")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using Mistral."""
        try:
            embeddings = []
            for text in texts:
                response = self.client.embeddings(
                    model=self.embedding_model,
                    input=text
                )
                embeddings.append(response.data[0].embedding)
            return embeddings
            
        except Exception as e:
            raise Exception(f"Error generating embeddings with Mistral: {str(e)}")
