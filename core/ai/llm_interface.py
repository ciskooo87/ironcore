"""
IronCore - Interface com LLM Local
"""
import requests
import json
from typing import Dict, List, Any, Optional
import logging
from config.llm_config import llm_config

logger = logging.getLogger(__name__)


class LLMInterface:
    """Interface unificada para modelos LLM"""
    
    def __init__(self, provider: str = "ollama", model: str = "llama2"):
        self.provider = provider
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Gera resposta do LLM"""
        
        if self.provider == "ollama":
            return self._generate_ollama(prompt, system_prompt, temperature, max_tokens)
        else:
            raise ValueError(f"Provider '{self.provider}' not supported")
    
    def _generate_ollama(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Gera resposta usando Ollama"""
        
        # Construir prompt completo
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        try:
            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                }
            }
            
            logger.info(f"Sending request to Ollama (model: {self.model})")
            
            response = requests.post(
                self.ollama_url,
                json=payload,
                timeout=120  # 2 minutos timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                logger.error(f"Ollama error: {response.status_code} - {response.text}")
                return f"Error: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            logger.error("Could not connect to Ollama. Is it running?")
            return "Error: Could not connect to Ollama. Make sure it's installed and running."
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error: {str(e)}"
    
    def test_connection(self) -> bool:
        """Testa conexão com o LLM"""
        try:
            if self.provider == "ollama":
                response = requests.get("http://localhost:11434/api/tags", timeout=5)
                return response.status_code == 200
            return False
        except:
            return False
    
    def list_models(self) -> List[str]:
        """Lista modelos disponíveis"""
        try:
            if self.provider == "ollama":
                response = requests.get("http://localhost:11434/api/tags", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    return [model["name"] for model in data.get("models", [])]
            return []
        except:
            return []
