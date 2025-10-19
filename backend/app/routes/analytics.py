from fastapi import APIRouter
import pandas as pd
import os

router = APIRouter()

@router.get("/")
def analytics():
    DATA_PATH = os.path.join(os.path.dirname(__file__), '../../data/furniture_dataset_cleaned.csv')
    df = pd.read_csv(DATA_PATH)

    # convert price to numeric if needed
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    
    top_brands = df['brand'].value_counts().head(10).to_dict()
    avg_price = float(df['price'].mean())
    total_products = len(df)
    
    return {
        "top_brands": top_brands,
        "average_price": avg_price,
        "total_products": total_products
    }
