from typing import List, Optional
import openai
from openai import OpenAI
import os
from .base import LLMProvider, ModelConfig

class OpenAIProvider(LLMProvider):
    """OpenAI implementation of LLM provider."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set")
        
        self.client = OpenAI(api_key=self.api_key)
        self.completion_model = ModelConfig.OPENAI_COMPLETION_MODEL
        self.embedding_model = ModelConfig.OPENAI_EMBEDDING_MODEL

    def generate_summary(self, text: str, team_context: Optional[str] = None) -> str:
        """Generate a summary using OpenAI."""
        system_prompt = ModelConfig.TEAM_PROMPTS.get(
            team_context, 
            "Summarize the following RBI circular text, highlighting key points and requirements."
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.completion_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Please summarize this RBI circular text:\n\n{text}"}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Error generating summary with OpenAI: {str(e)}")

    def generate_response(self, query: str, context: List[str]) -> str:
        """Generate a response using OpenAI."""
        context_text = "\n\n".join(context)
        prompt = ModelConfig.RAG_PROMPT_TEMPLATE.format(
            context=context_text,
            question=query
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.completion_model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions about RBI circulars based on the provided context."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Error generating response with OpenAI: {str(e)}")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI."""
        try:
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=texts
            )
            return [embedding.embedding for embedding in response.data]
            
        except Exception as e:
            raise Exception(f"Error generating embeddings with OpenAI: {str(e)}")
