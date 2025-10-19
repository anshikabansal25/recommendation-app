import pandas as pd
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
import time

# ---------------- CONFIG ----------------
PINECONE_API_KEY = ""
INDEX_NAME = ""
DATA_PATH = r"C:/Users/HP/Desktop/recommendation web app/data/furniture_dataset_cleaned.csv"
EMBED_COLS = ["title", "description"]
EMBED_DIM = 384
BATCH_SIZE = 50
# ----------------------------------------

print("🚀 Starting data upload with FREE local embeddings...")

# Initialize Sentence Transformer (FREE - runs locally)
print("📦 Loading embedding model...")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')  # 384 dimensions
print("✅ Model loaded!")

# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)

# Delete old index if exists and create new one
existing_indexes = [idx.name for idx in pc.list_indexes()]
print(f"📋 Existing indexes: {existing_indexes}")

if INDEX_NAME in existing_indexes:
    print(f"🗑️  Deleting old index: {INDEX_NAME}")
    pc.delete_index(INDEX_NAME)
    time.sleep(5)  # Wait for deletion

print(f"🔨 Creating new index: {INDEX_NAME}")
pc.create_index(
    name=INDEX_NAME,
    dimension=EMBED_DIM,
    metric="cosine",
    spec=ServerlessSpec(cloud="aws", region="us-east-1")
)

# Wait for index to be ready
print("⏳ Waiting for index to be ready...")
time.sleep(10)

# Connect to index
index = pc.Index(INDEX_NAME)
time.sleep(2)

print(f"📊 Index stats before upload: {index.describe_index_stats()}")

# Load dataset
print(f"📂 Loading dataset from: {DATA_PATH}")
df = pd.read_csv(DATA_PATH)
print(f"✅ Loaded {len(df)} rows")
print(f"📋 Columns: {df.columns.tolist()}")

# Function to get embedding using local model (FREE!)
def get_embedding(text):
    try:
        embedding = embedding_model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    except Exception as e:
        print(f"❌ Error getting embedding: {e}")
        raise

# Prepare vectors for upsert
vectors_to_upsert = []
uploaded_count = 0
failed_count = 0

print("🔄 Starting data upload...")
for idx, row in tqdm(df.iterrows(), total=len(df), desc="Processing rows"):
    try:
        # Combine text columns for embedding
        text_parts = []
        for col in EMBED_COLS:
            if col in df.columns and pd.notna(row.get(col)):
                text_parts.append(str(row[col]))
        
        text_for_embedding = " ".join(text_parts)
        
        if not text_for_embedding.strip():
            print(f"⚠️  Warning: Empty text for row {idx}, skipping")
            failed_count += 1
            continue
        
        # Get embedding using FREE local model
        vector = get_embedding(text_for_embedding)

        # Prepare metadata - handle missing values properly
        metadata = {}
        
        # Only add fields that exist in the dataframe
        if "title" in df.columns and pd.notna(row.get("title")):
            metadata["title"] = str(row["title"])
        else:
            metadata["title"] = "Unknown Product"
            
        if "brand" in df.columns and pd.notna(row.get("brand")):
            metadata["brand"] = str(row["brand"])
        else:
            metadata["brand"] = "Unknown"
            
        if "price" in df.columns and pd.notna(row.get("price")):
            # Clean price string: remove $ and commas, then convert to float
            price_str = str(row["price"]).replace("$", "").replace(",", "").strip()
            try:
                metadata["price"] = float(price_str)
            except (ValueError, AttributeError):
                metadata["price"] = 0.0
        else:
            metadata["price"] = 0.0
            
        if "image_url" in df.columns and pd.notna(row.get("image_url")):
            metadata["image_url"] = str(row["image_url"])
        else:
            metadata["image_url"] = ""
            
        if "description" in df.columns and pd.notna(row.get("description")):
            metadata["description"] = str(row["description"])
        else:
            metadata["description"] = "No description available"
            
        if "material" in df.columns and pd.notna(row.get("material")):
            metadata["material"] = str(row["material"])
        else:
            metadata["material"] = ""
            
        if "color" in df.columns and pd.notna(row.get("color")):
            metadata["color"] = str(row["color"])
        else:
            metadata["color"] = ""

        # Create vector dict with metadata
        vector_dict = {
            "id": str(row.get("id", idx)),
            "values": vector,
            "metadata": metadata
        }
        
        vectors_to_upsert.append(vector_dict)

        # Upsert in batches
        if len(vectors_to_upsert) >= BATCH_SIZE:
            try:
                index.upsert(vectors=vectors_to_upsert)
                uploaded_count += len(vectors_to_upsert)
                print(f"✅ Uploaded batch, total: {uploaded_count}")
                vectors_to_upsert = []
            except Exception as e:
                print(f"❌ Error upserting batch: {e}")
                failed_count += len(vectors_to_upsert)
                vectors_to_upsert = []
                
    except Exception as e:
        print(f"❌ Error processing row {idx}: {e}")
        failed_count += 1
        continue

# Upsert remaining vectors
if vectors_to_upsert:
    try:
        index.upsert(vectors=vectors_to_upsert)
        uploaded_count += len(vectors_to_upsert)
        print(f"✅ Uploaded final batch, total: {uploaded_count}")
    except Exception as e:
        print(f"❌ Error upserting final batch: {e}")
        failed_count += len(vectors_to_upsert)

# Wait for vectors to be indexed
print("⏳ Waiting for vectors to be indexed...")
time.sleep(5)

# Check final stats
final_stats = index.describe_index_stats()
print("\n" + "="*60)
print("🎉 UPLOAD COMPLETE!")
print("="*60)
print(f"✅ Total vectors uploaded: {uploaded_count}")
print(f"❌ Failed uploads: {failed_count}")
print(f"📊 Index stats: {final_stats}")
print(f"📈 Vector count in index: {final_stats.get('total_vector_count', 0)}")
print(f"💡 Embedding model: all-MiniLM-L6-v2 (FREE)")
print(f"🎯 Dimension: {EMBED_DIM}")
print("="*60)

# Test a sample query
print("\n🧪 Testing sample query...")
test_query = "modern sofa"
test_embedding = get_embedding(test_query)
test_results = index.query(vector=test_embedding, top_k=3, include_metadata=True)

print(f"Query: '{test_query}'")
print(f"Results found: {len(test_results.get('matches', []))}")
for i, match in enumerate(test_results.get('matches', [])[:3], 1):
    print(f"\n{i}. {match.get('metadata', {}).get('title', 'N/A')}")
    print(f"   Price: ${match.get('metadata', {}).get('price', 0)}")
    print(f"   Score: {match.get('score', 0):.4f}")

print("\n✅ All done! Your backend should work now!")