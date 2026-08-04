import base64
from io import BytesIO

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

from .byte_to_image import bytes_to_grayscale_image, image_to_png_bytes
from .inference import load_model, predict

app = FastAPI(title="MalVision API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB


@app.on_event("startup")
def _warm_up_model() -> None:
    load_model()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


def _validate_upload(data: bytes) -> None:
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File exceeds 20 MB limit.")


def _build_response(image: Image.Image, filename: str | None, file_size_bytes: int) -> dict:
    result = predict(image)

    preview_png = image_to_png_bytes(image)
    result["image_preview"] = "data:image/png;base64," + base64.b64encode(preview_png).decode("ascii")
    result["filename"] = filename
    result["file_size_bytes"] = file_size_bytes
    result["generated_image_size"] = list(image.size)

    return result


@app.post("/predict")
async def predict_file(file: UploadFile = File(...)) -> dict:

    data = await file.read()
    _validate_upload(data)

    try:
        image = bytes_to_grayscale_image(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _build_response(image, file.filename, len(data))


@app.post("/predict-image")
async def predict_image(file: UploadFile = File(...)) -> dict:

    data = await file.read()
    _validate_upload(data)

    try:
        image = Image.open(BytesIO(data))
        image.load()
    except UnidentifiedImageError as exc:
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid image.") from exc

    return _build_response(image, file.filename, len(data))
