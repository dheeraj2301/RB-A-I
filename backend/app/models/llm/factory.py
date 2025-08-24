from typing import Optional
from .base import LLMProvider
from .openai_provider import OpenAIProvider
from .mistral_provider import MistralProvider
from .local_provider import LocalProvider

class LLMFactory:
    """Factory class for creating LLM providers."""
    
    PROVIDERS = {
        "openai": OpenAIProvider,
        "mistral": MistralProvider,
        "local": LocalProvider
    }
    
    @staticmethod
    def create_provider(provider_name: str) -> Optional[LLMProvider]:
        """
        Create and return an LLM provider instance.
        
        Args:
            provider_name: Name of the provider ("openai" or "mistral")
            
        Returns:
            LLMProvider instance or None if provider not found
        """
        provider_class = LLMFactory.PROVIDERS.get(provider_name.lower())
        if not provider_class:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        try:
            return provider_class()
        except Exception as e:
            raise Exception(f"Error creating {provider_name} provider: {str(e)}")

    @staticmethod
    def get_available_providers() -> list[str]:
        """Return list of available provider names."""
        return list(LLMFactory.PROVIDERS.keys())
