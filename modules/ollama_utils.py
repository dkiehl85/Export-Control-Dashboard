from langchain_community.llms import Ollama

def get_local_llm(model="llama3"):
    """
    Returns a local LLM instance using Ollama.
    Default model is 'llama3', but you can change this.
    """
    return Ollama(model=model)
