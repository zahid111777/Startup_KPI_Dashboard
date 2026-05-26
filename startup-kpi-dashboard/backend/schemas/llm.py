from pydantic import BaseModel
from typing import Optional, Dict, Any


class LLMRequest(BaseModel):
    prompt: str
    context: Optional[Dict[str, Any]] = None


class LLMResponse(BaseModel):
    content: str
    provider: str
    model: str


class ProviderStatus(BaseModel):
    provider: str
    available: bool
    model: str


class ProviderUpdate(BaseModel):
    provider: str
    api_key: str


class QARequest(BaseModel):
    question: str
