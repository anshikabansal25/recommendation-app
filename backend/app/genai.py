from transformers import pipeline

# Use a lightweight text generation model
gen_pipeline = pipeline("text-generation", model="google/flan-t5-small")

def generate_description(title, description):
    prompt = f"Generate a creative product description for: {title}. Base info: {description}"
    result = gen_pipeline(prompt, max_length=50, do_sample=True)
    return result[0]['generated_text']
