"""First-run model/data initialization, observable and restartable."""

from services.data import Store
from services.security import internal_token


def main():
    internal_token()
    print("Loading and validating the supplied tables...", flush=True)
    store = Store().load()
    store.ensure_documents()
    print("OCR complete. Warming multilingual semantic search...", flush=True)
    store.search("soybean leaf rust", limit=5)
    if not store.knowledge_status.get("available"):
        raise RuntimeError(
            "Embedding initialization failed: " + str(store.knowledge_status)
        )
    print("Warming photo model; transcription uses the Groq cloud API...", flush=True)
    from services.speech import vision_model

    vision_model()
    from services.providers import LanguageModel

    model = LanguageModel()
    state = model.configuration()["status"]
    print(
        f"Groq language model: {model.model}; configuration: {state}. No local LLM.",
        flush=True,
    )
    print(
        "Photo and embedding models and source data initialized. Cloud speech needs GROQ_API_KEY.",
        flush=True,
    )


if __name__ == "__main__":
    main()
