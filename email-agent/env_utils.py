import os

def doublecheck_env(example_file: str):
    print("✅ Checking environment variables...")
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("❌ Missing OPENAI_API_KEY in .env file")
    print("OPENAI_API_KEY found ✓")
