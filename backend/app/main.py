from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer
from typing import List, Optional

# Initialize FastAPI
app = FastAPI(title="Furniture Recommendation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for dev only - restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ---------------- CONFIG ----------------
PINECONE_API_KEY = "API_KEY"  # Only need Pinecone key now
INDEX_NAME = "your_index"
EMBED_DIM = 384
# ----------------------------------------

# Initialize Sentence Transformer (FREE - runs locally)
print("Loading embedding model...")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')  # 384 dimensions
print("✅ Model loaded!")

# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(INDEX_NAME)

# Request/Response schemas
class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5
    max_price: Optional[float] = None
    min_price: Optional[float] = None

class SimilarProductRequest(BaseModel):
    product_id: str
    top_k: Optional[int] = 5

# Helper functions
def get_embedding(text: str) -> List[float]:
    """Get embedding using local Sentence Transformer model"""
    try:
        embedding = embedding_model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating embedding: {str(e)}")

# API Endpoints
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "message": "Furniture Recommendation API (Local Embeddings)",
        "model": "all-MiniLM-L6-v2",
        "endpoints": {
            "POST /recommend": "Get product recommendations",
            "POST /similar": "Find similar products",
            "GET /stats": "Get index statistics"
        }
    }

@app.get("/stats")
async def get_stats():
    """Get Pinecone index statistics"""
    try:
        stats = index.describe_index_stats()
        return {
            "total_products": stats.get('total_vector_count', 0),
            "dimension": stats.get('dimension', 0),
            "index_fullness": stats.get('index_fullness', 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stats: {str(e)}")

@app.post("/recommend")
async def recommend(request: QueryRequest):
    """
    Get product recommendations based on natural language query
    
    Example request:
    {
        "query": "comfortable modern sofa for living room",
        "top_k": 5,
        "max_price": 1000
    }
    """
    try:
        # Generate embedding for the query (FREE - runs locally)
        query_embedding = get_embedding(request.query)
        
        # Build filters if price constraints provided
        filters = {}
        if request.max_price is not None and request.min_price is not None:
            filters["price"] = {"$gte": request.min_price, "$lte": request.max_price}
        elif request.max_price is not None:
            filters["price"] = {"$lte": request.max_price}
        elif request.min_price is not None:
            filters["price"] = {"$gte": request.min_price}
        
        # Query Pinecone
        pinecone_results = index.query(
            vector=query_embedding,
            top_k=request.top_k,
            include_metadata=True,
            filter=filters if filters else None
        )
        
        products = []
        for match in pinecone_results["matches"]:
            metadata = match["metadata"]
            
            # Format for React frontend
            products.append({
                "id": match["id"],
                "title": metadata.get("title", "Unknown"),
                "brand": metadata.get("brand", "Unknown"),
                "price": float(metadata.get("price", 0)),
                "image": metadata.get("image_url", ""),
                "description": metadata.get('description', 'No description available'),
                "material": metadata.get("material"),
                "color": metadata.get("color"),
                "similarity_score": float(match["score"])
            })
        
        # Return format matching React frontend expectations
        return {
            "result": f"Found {len(products)} recommendations",
            "products": products
        }
    
    except Exception as e:
        print(f"Error in recommend: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing recommendation: {str(e)}")

@app.post("/similar")
async def find_similar(request: SimilarProductRequest):
    """
    Find similar products based on a product ID
    
    Example request:
    {
        "product_id": "123",
        "top_k": 5
    }
    """
    try:
        # Fetch the product vector
        product = index.fetch(ids=[request.product_id])
        
        if not product['vectors'] or request.product_id not in product['vectors']:
            raise HTTPException(status_code=404, detail=f"Product {request.product_id} not found")
        
        product_vector = product['vectors'][request.product_id]['values']
        
        # Find similar products
        results = index.query(
            vector=product_vector,
            top_k=request.top_k + 1,  # +1 because it includes itself
            include_metadata=True
        )
        
        products = []
        for match in results['matches']:
            # Skip the product itself
            if match['id'] == request.product_id:
                continue
            
            metadata = match['metadata']
            products.append({
                "id": match["id"],
                "title": metadata.get("title", "Unknown"),
                "brand": metadata.get("brand", "Unknown"),
                "price": float(metadata.get("price", 0)),
                "image": metadata.get("image_url", ""),
                "description": metadata.get("description", "No description available"),
                "material": metadata.get("material"),
                "color": metadata.get("color"),
                "similarity_score": float(match["score"])
            })
            
            if len(products) >= request.top_k:
                break
        
        return {
            "result": f"Found {len(products)} similar products",
            "products": products
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error finding similar products: {str(e)}")

# Run with: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)