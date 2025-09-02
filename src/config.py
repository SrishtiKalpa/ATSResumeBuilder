import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Model configuration
DEFAULT_MODEL = os.getenv('DEFAULT_MODEL', 'llama3:latest')
USE_OPENAI = os.getenv('USE_OPENAI', 'false').lower() == 'true'
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Validate OpenAI configuration
if USE_OPENAI and not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is required when using OpenAI")
