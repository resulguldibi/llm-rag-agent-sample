# Local LLM RAG Agent (PDF + DOCX + REST API)

Bu proje, yerel LLM ve VectorDB kullanan bir RAG (Retrieval-Augmented Generation) API'si sağlar.

Akis:
1. Dokumanlar (PDF/DOCX) parse edilir ve chunk'lara bolunur.
2. Chunk'lar Ollama embedding modeli ile vektore cevrilir ve Qdrant'a yazilir.
3. REST API'ye gelen soru icin benzer chunk'lar VectorDB'den cekilir.
4. Soru + ilgili chunk'lar local LLM'e (Ollama) gonderilir ve cevap uretilir.

## Teknolojiler

- FastAPI (REST API)
- Qdrant local mode (VectorDB)
- Ollama (local LLM + embedding)
- pypdf + python-docx (dokuman okuma)

## Kurulum

1. Sanal ortam:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Paketleri kur:

```bash
pip install -r requirements.txt
```

3. Ortam dosyasi:

```bash
cp .env.example .env
```

4. Ollama modelini hazirla:

```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

## API Calistirma

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Docker ile Calistirma

1. Ollama lokal ortamda calisiyor olmali (`11434` portu).
2. Gerekli modelleri yukleyin:

```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

3. Servisi ayağa kaldirin:

```bash
docker compose up -d --build
```

4. Durum kontrolu:

```bash
docker compose ps
curl http://localhost:8000/health
```

5. Durdurmak icin:

```bash
docker compose down
```

## Endpoints

- `GET /health`: Servis durumu
- `POST /ingest`: Verilen klasordeki dokumanlari VectorDB'ye ekler
- `POST /ask`: Soru sorar, once retrieval yapar sonra LLM'den cevap alir

### Ingest Ornegi

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"folder_path":"./data/docs"}'
```

### Ask Ornegi

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Bu dokumanlarda iade politikasi nedir?", "top_k":4}'
```

## Notlar

- Varsayilan olarak sadece `.pdf` ve `.docx` uzantilari ingest edilir.
- VectorDB verisi `VECTOR_DB_PATH` altinda kalici tutulur.
- Embedding modeli `.env` icindeki `OLLAMA_EMBED_MODEL` ile degistirilebilir.
- `top_k` degerini soruya gore artirabilirsiniz.
