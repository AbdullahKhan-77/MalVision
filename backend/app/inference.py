from pathlib import Path

import torch
from PIL import Image

from .classes import CLASS_NAMES
from .model import MalVisionCNN

WEIGHTS_PATH = Path(__file__).resolve().parent.parent.parent / "malvision_model.pth"
IMAGE_SIZE = (128, 128)

_device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
_model: MalVisionCNN | None = None


def load_model() -> MalVisionCNN:
    global _model
    if _model is None:
        model = MalVisionCNN(num_classes=len(CLASS_NAMES))
        state_dict = torch.load(WEIGHTS_PATH, map_location=_device)
        model.load_state_dict(state_dict)
        model.to(_device)
        model.eval()
        _model = model
    return _model


def preprocess(image: Image.Image) -> torch.Tensor:
    """Grayscale -> resize(128,128) -> tensor in [0,1], matching training transform."""
    image = image.convert("L").resize(IMAGE_SIZE, Image.BILINEAR)
    tensor = torch.frombuffer(bytearray(image.tobytes()), dtype=torch.uint8)
    tensor = tensor.reshape(1, 1, IMAGE_SIZE[1], IMAGE_SIZE[0]).float() / 255.0
    return tensor


def predict(image: Image.Image) -> dict:
    model = load_model()
    tensor = preprocess(image).to(_device)

    with torch.no_grad():
        logits = model(tensor)
        probabilities = torch.softmax(logits, dim=1)[0]
        confidence, predicted_idx = torch.max(probabilities, dim=0)

    top_k = torch.topk(probabilities, k=min(5, len(CLASS_NAMES)))
    top_predictions = [
        {"family": CLASS_NAMES[idx], "confidence": round(prob.item(), 4)}
        for prob, idx in zip(top_k.values, top_k.indices)
    ]

    return {
        "predicted_family": CLASS_NAMES[predicted_idx.item()],
        "confidence": round(confidence.item(), 4),
        "top_predictions": top_predictions,
    }
