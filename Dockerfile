# Dockerfile untuk deploy GRATIS di Hugging Face Spaces (tanpa kartu kredit).
# Hugging Face menjalankan container ini dan mengarahkan trafik ke port 7860.
FROM python:3.11-slim

WORKDIR /app

# Install dependencies dulu (biar cache build efisien)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode
COPY . .

# Hugging Face Spaces memakai port 7860
ENV PORT=7860
EXPOSE 7860

CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-7860}"]
