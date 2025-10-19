from fastapi import APIRouter
from pydantic import BaseModel
from app.models.nlp_model import generate_recommendations
from app.genai import generate_description

router = APIRouter()

class PromptRequest(BaseModel):
    prompt: str
    top_k: int = 5

@router.post("/")
def recommend_products(request: PromptRequest):
    recommendations = generate_recommendations(request.prompt, top_k=request.top_k)
    
    for rec in recommendations:
        rec['generated_description'] = generate_description(rec['title'], rec['description'])
    
    return {"recommendations": recommendations}
