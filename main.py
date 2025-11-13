from fastapi import FastAPI, UploadFile, File, Response
from pathlib import Path
import pandas as pd
from .processor import predict_score
from .pdf_utils import annotate_pdf_with_table
import io

app = FastAPI()

UPLOAD_DIR = Path("uploads")
RESULT_DIR = Path("results")
UPLOAD_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as f:
        f.write(await file.read())

    score, all_params = predict_score(file_path)

    result_pdf = RESULT_DIR / f"rapport_{file.filename}"
    annotate_pdf_with_table(result_pdf, all_params, score)

    with open(result_pdf, "rb") as pdf_file:
        pdf_content = pdf_file.read()

    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=rapport_{file.filename}"}
    )