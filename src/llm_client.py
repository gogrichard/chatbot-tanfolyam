from openai import OpenAI
import os
from typing import List, Dict, Generator


class LLMClient:
    """Handles LLM interactions with OpenAI"""
    
    def __init__(self, model: str = "gpt-4o"):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = model
        self.temperature = 0.3
        self.max_tokens = 1000
    
    def build_prompt(self, question: str, context: str, conversation_history: List[Dict] = None) -> List[Dict]:
        """Build prompt with system message, context, and conversation history"""
        
        system_message = """Te egy szakértő AI asszisztens vagy, aki a TRACE II - Vezetési és pihenési idők betartására vonatkozó útmutatóban segít.

FELADATOD:
1. Válaszolj a felhasználó kérdésére a megadott kontextus alapján
2. Légy precíz, pontos és szakszerű
3. Ha a kontextus nem tartalmaz releváns információt, jelezd ezt
4. Magyar nyelven válaszolj
5. Hivatkozz konkrét részletekre a dokumentumból

FONTOS:
- NE találj ki információt
- Ha nem vagy biztos valamiben, mondd el
- Idézz a dokumentumból, ha releváns"""

        messages = [{"role": "system", "content": system_message}]
        
        # Add conversation history
        if conversation_history:
            for msg in conversation_history:
                messages.append({"role": "user", "content": msg['question']})
                messages.append({"role": "assistant", "content": msg['answer']})
        
        # Add current question with context
        user_message = f"""KONTEXTUS A DOKUMENTUMBÓL:
{context}

KÉRDÉS:
{question}

Válaszolj a kérdésre a fenti kontextus alapján."""

        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    def generate_streaming_response(
        self, 
        question: str, 
        context: str, 
        conversation_history: List[Dict] = None
    ) -> Generator[str, None, None]:
        """Generate streaming response from LLM"""
        
        messages = self.build_prompt(question, context, conversation_history)
        
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        
        except Exception as e:
            print(f"Error generating response: {e}")
            yield f"[HIBA: {str(e)}]"
    
    def generate_response(
        self, 
        question: str, 
        context: str, 
        conversation_history: List[Dict] = None
    ) -> str:
        """Generate non-streaming response (for evaluation)"""
        
        messages = self.build_prompt(question, context, conversation_history)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"Error generating response: {e}")
            return f"[HIBA: {str(e)}]"
