"""
APIConfiguration file
Wisdom spectrum AI GLM-4 Configuration
Notice：For production environment, please use environment variables or.envFile transfer API Key，Don't hard code
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# Wisdom spectrum AI (ZhipuAI) Configuration
# ============================================================
ZHIPU_API_KEY: str = os.getenv("ZHIPU_API_KEY", "your_api_key_here")
ZHIPU_MODEL: str = "glm-4.7"        # using glm-4.7，good stability、Low latency
ZHIPU_MAX_TOKENS: int = 4096
ZHIPU_TEMPERATURE: float = 0.1           # low temperature，Reduce hallucinations，Ensure stable output

# LLMRequest timeout（Second）
LLM_TIMEOUT: int = 60