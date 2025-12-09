FROM continuumio/miniconda3

COPY src/rag.yaml /app/rag.yaml

# Install system libs for PDF parsing
RUN conda env create --name app -f /app/rag.yaml && \
    conda clean --all --yes

COPY config.yaml /app/config.yaml
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py /app/app.py
RUN mkdir -p /app/pdfs /app/chroma

EXPOSE 8501

# Activate environment when container starts
SHELL ["conda", "run", "-n", "seq", "/bin/bash", "-c"]

# Set working directory
WORKDIR /app

# Ensure conda environment is activated in interactive shells
SHELL ["/bin/bash", "-c"]
RUN echo "conda activate app" >> ~/.bashrc

#CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
CMD ["bash"]