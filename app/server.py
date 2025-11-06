from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from langserve import add_routes
from starlette.staticfiles import StaticFiles
import os
import shutil
import subprocess
import sys
from app.rag_chain import final_chain
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/rag/static", StaticFiles(directory="./pdf-documents"), name="static")

@app.get("/")
async def redirect_root_to_docs():
    return RedirectResponse("/docs")

# BASE_DIR = Path(__file__).resolve().parent.parent 
# pdf_directory = BASE_DIR / "pdf-documents"

# # Đảm bảo thư mục tồn tại, nếu không có thì tạo
# os.makedirs(pdf_directory, exist_ok=True)

# @app.post("/upload")
# async def upload_files(files: list[UploadFile] = File(...)):
#     for file in files:
#         try:
#             # file_path = os.path.join(pdf_directory, file.filename)
#             # with open(file_path, "wb") as buffer:
#             #     shutil.copyfileobj(file.file, buffer)
#             file_path = pdf_directory / file.filename
#             contents = await file.read()
#             file_path.write_bytes(contents)
#         except Exception as e:
#             raise HTTPException(status_code=500, detail=f"Could not save file: {e}")
    
#     return {"message": "Files uploaded successfully", "filenames": [file.filename for file in files]}
pdf_directory = "./pdf-documents"

@app.post("/upload")
async def upload_files(files: list[UploadFile] = File(...)):
    for file in files:
        try:
            file_path = os.path.join(pdf_directory, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Could not save file: {e}")
    
    return {"message": "Files uploaded successfully", "filenames": [file.filename for file in files]}


# @app.post("/load-and-process-pdfs")
# async def load_and_process_pdfs():
#     try:
#         result = subprocess.run(
#             [sys.executable, "./rag-data-loader/rag_load_and_process.py"],
#             check=True
#         )
#         return {"message": "PDFs loaded and processed successfully", "stdout": result.stdout}
#     except subprocess.CalledProcessError as e:
#         return {"error": "Failed to execute script", "stdout": e.stdout, "stderr": e.stderr}
@app.post("/load-and-process-pdfs")
async def load_and_process_pdfs():
    try:
        # THAY ĐỔI LỚN: Thêm stdout=sys.stdout và stderr=sys.stderr
        subprocess.run(
            [sys.executable, "./rag-data-loader/rag_load_and_process.py"], 
            check=True, 
            stdout=sys.stdout,  # Chuyển tiếp output thường (print)
            stderr=sys.stderr,   # Chuyển tiếp lỗi (error)
            env=os.environ.copy() 
        )
        return {"message": "PDFs loaded and processed successfully"}
    except subprocess.CalledProcessError as e:
        # Nếu có lỗi, log (stdout, stderr) sẽ hiển thị trên console nhờ các tham số trên
        return {"error": "Failed to execute script"}


# Edit this to add the chain you want to add
add_routes(app, final_chain, path="/rag")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
