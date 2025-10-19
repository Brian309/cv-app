from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pypdf import PdfReader
import docx2txt, os, re

app = FastAPI(title="extractor-texto")
ALLOWED = {".pdf",".docx",".txt",".md"}

def normalize_text(s:str)->str:
    s = s.replace("\x00"," ")
    s = re.sub(r"\s+"," ", s)
    return s.strip()

@app.get("/healthz")
def healthz(): return {"ok": True}

@app.post("/extraer")
async def extraer(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename.lower())[1]
    if ext not in ALLOWED:
        raise HTTPException(400, f"Formato no permitido: {ext}")

    content = await file.read()
    text = ""
    if ext == ".pdf":
        import io
        reader = PdfReader(io.BytesIO(content))
        text = "\n".join([p.extract_text() or "" for p in reader.pages])
    elif ext == ".docx":
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=True) as f:
            f.write(content); f.flush()
            text = docx2txt.process(f.name) or ""
    else:  # txt/md
        text = content.decode("utf-8","ignore")

    text = normalize_text(text or "")
    return JSONResponse({
        "nombre_archivo": file.filename,
        "longitud_texto": len(text),
        "texto_extraido": text[:20000]  # recorta para respuestas grandes
    })
