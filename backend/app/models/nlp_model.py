from sentence_transformers import SentenceTransformer
import pandas as pd
import torch
from pinecone import Pinecone, ServerlessSpec

# Path to your dataset
DATA_PATH = r"C:\Users\HP\Desktop\recommendation web app\data\furniture_dataset_cleaned.csv"
df = pd.read_csv(DATA_PATH)

# Combine title + description
df['text_for_embedding'] = df['title'].astype(str) + " " + df['description'].astype(str)

# Load model
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# Compute embeddings
df['embedding'] = df['text_for_embedding'].apply(lambda x: embed_model.encode(x, convert_to_tensor=True))

# Initialize Pinecone client
pc = Pinecone(api_key="")  # 🔒 Replace this
index_name = ""                # ⚙️ Change if different

# If index doesn’t exist, create one
if index_name not in [i.name for i in pc.list_indexes()]:
    pc.create_index(
        name=index_name,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="")  # or match your region
    )

index = pc.Index(index_name)

# Upload embeddings
for i, row in df.iterrows():
    index.upsert(vectors=[(str(row['uniq_id']), row['embedding'].cpu().numpy().tolist())])

print("✅ Embeddings uploaded successfully to Pinecone!")

# Function to get recommendations
def generate_recommendations(prompt, top_k=5):
    query_embedding = embed_model.encode(prompt, convert_to_tensor=True)
    results = index.query(vector=query_embedding.cpu().numpy().tolist(), top_k=top_k, include_values=False)

    recommendations = []
    for match in results.matches:
        pid = match.id
        product = df[df['uniq_id'] == pid].iloc[0]
        recommendations.append({
            "title": product['title'],
            "description": product['description'],
            "images": eval(product['images']) if isinstance(product['images'], str) else product['images']
        })
    return recommendations
