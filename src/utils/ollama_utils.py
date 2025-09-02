import ollama
import openai
from openai import OpenAI
from typing import Optional, Tuple
import os
from ..config import DEFAULT_MODEL, USE_OPENAI, OPENAI_API_KEY

if USE_OPENAI:
    client = OpenAI(api_key=OPENAI_API_KEY)

def check_ollama_connection() -> Tuple[bool, str]:
    """
    Check if the required model is available (either Ollama or OpenAI)
    
    Returns:
        tuple: (bool, str) - (is_connected, message)
    """
    if USE_OPENAI:
        try:
            # Simple API call to verify the OpenAI key
            client.models.list()
            return True, f"Connected to OpenAI with model: {DEFAULT_MODEL}"
        except Exception as e:
            return False, f"OpenAI connection failed: {str(e)}. Please check your API key."
    else:
        try:
            models = ollama.list()
            model_names = [model['name'] for model in models.get('models', [])]
            
            # Check if the default model is available
            if any(DEFAULT_MODEL in name for name in model_names):
                return True, f"Connected to Ollama with model: {DEFAULT_MODEL}"
            else:
                return False, f"Model {DEFAULT_MODEL} not found. Please install it with: ollama pull {DEFAULT_MODEL}"
        except Exception as e:
            return False, f"Ollama connection failed: {str(e)}. Make sure Ollama is running and accessible."

def generate_text(prompt: str, model: Optional[str] = None, temperature: float = 0.7, max_tokens: int = 4000) -> str:
    """
    Generate text using either Ollama or OpenAI API based on configuration
    
    Args:
        prompt (str): The prompt to send to the model
        model (str, optional): The model to use. Defaults to value from config.
        temperature (float): Controls randomness (0.0 to 1.0)
        max_tokens (int): Maximum number of tokens to generate
        
    Returns:
        str: Generated text response
    """
    model = model or DEFAULT_MODEL
    
    if USE_OPENAI:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error generating text with OpenAI: {str(e)}")
    else:
        try:
            response = ollama.generate(
                model=model,
                prompt=prompt,
                options={
                    'temperature': temperature,
                    'num_predict': max_tokens
                }
            )
            return response['response']
        except Exception as e:
            raise Exception(f"Error generating text with Ollama: {str(e)}")

def extract_keywords_from_jd(jd_text: str, model: Optional[str] = None) -> str:
    """
    Extract keywords and analysis from job description
    
    Args:
        jd_text (str): Job description text
        model (str): Model to use for analysis
        
    Returns:
        str: Formatted analysis of the job description
    """
    prompt = f"""
    Analyze the following job description and extract:
    1. Key technical skills and tools
    2. Required qualifications
    3. Important keywords for ATS optimization
    4. Company name (if mentioned)
    5. Job role/title
    
    Job Description:
    {jd_text}
    
    Please format your response as:
    KEYWORDS: [comma-separated list]
    SKILLS: [comma-separated list]
    QUALIFICATIONS: [comma-separated list]
    COMPANY: [company name]
    ROLE: [job title]
    """
    
    try:
        analysis = generate_text(prompt, model=model)
        return analysis
    except Exception as e:
        raise Exception(f"Error analyzing job description: {str(e)}")
