import pandas as pd
import os

# --- 🔧 Dynamic path detection ---
# Get current script directory
BASE_DIR = os.path.dirname(__file__)

# Try both possible locations automatically
POSSIBLE_PATHS = [
    os.path.join(BASE_DIR, '../../../data/furniture_dataset.csv'),  # data outside backend
    os.path.join(BASE_DIR, '../../data/furniture_dataset.csv'),     # data inside backend/app/data
]

RAW_DATA_PATH = None
for path in POSSIBLE_PATHS:
    if os.path.exists(path):
        RAW_DATA_PATH = path
        break

if RAW_DATA_PATH is None:
    raise FileNotFoundError("❌ furniture_dataset.csv not found in either /data/ or /backend/app/data/")

# Cleaned data path (same folder where raw was found)
CLEANED_DATA_PATH = os.path.join(os.path.dirname(RAW_DATA_PATH), "furniture_dataset_cleaned.csv")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Perform cleaning on dataset:
    - Remove duplicates
    - Strip whitespace from string columns
    - Fill missing values
    """
    # Remove duplicates
    df = df.drop_duplicates()

    # Strip whitespace from all string columns
    str_cols = df.select_dtypes(include=['object']).columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    # Fill missing values
    df = df.fillna('N/A')

    return df


def main():
    print(f"✅ Loading dataset from: {os.path.abspath(RAW_DATA_PATH)}")

    # Load raw dataset
    df = pd.read_csv(RAW_DATA_PATH)
    print(f"📊 Raw data shape: {df.shape}")

    # Clean dataset
    df_cleaned = clean_data(df)
    print(f"🧹 Cleaned data shape: {df_cleaned.shape}")

    # Ensure output directory exists
    os.makedirs(os.path.dirname(CLEANED_DATA_PATH), exist_ok=True)

    # Save cleaned dataset
    df_cleaned.to_csv(CLEANED_DATA_PATH, index=False)
    print(f"💾 Cleaned data saved to: {os.path.abspath(CLEANED_DATA_PATH)}")

    # Show a preview
    print("\n🔍 Sample cleaned data:")
    print(df_cleaned.head(3).to_string(index=False))


if __name__ == "__main__":
    main()
