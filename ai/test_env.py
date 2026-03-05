import torch
import faiss
import langchain
import django

print("Torch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
print("FAISS version:", faiss.__version__)
print("LangChain version:", langchain.__version__)
print("Django version:", django.get_version())
