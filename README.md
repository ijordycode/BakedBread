# BakedBread

RAG work in progress

```bash
docker run -it `
  -p 8501:8501 `
  -v ${PWD}\pdfs:/app/pdfs `
  -v ${PWD}\chroma:/app/chroma `
  -v ${PWD}\config.yaml:/src/config.yaml `
  rag-openai
```

```bash
conda activate rag-openai
streamlit run app.py --server.address=0.0.0.0
```

