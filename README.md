# MalVision

### Binary-to-Image Malware Classification using CNNs

**Author:** Abdullah Khan
**Program:** BS Computer Science, FAST-NUCES Lahore
**Category:** AI / Systems — Full-Stack Machine Learning Application

---

## What This Project Does

This project detects and classifies malware **without running it**. The core idea:
an executable file is just a sequence of bytes (each byte a number 0–255). A grayscale
image is *also* just a grid of numbers 0–255 (pixel brightnesses). So we convert a
binary file into a grayscale image, then train a Convolutional Neural Network (CNN)
to recognize which malware family that image belongs to — based on the visual textures
that different malware families produce (a published technique from Nataraj et al.).

The final system is full-stack:
- a **trained CNN** (PyTorch) that classifies malware-family images,
- a **FastAPI backend** that accepts an uploaded file, converts it to an image, and runs the model,
- a **React frontend** where a user uploads a file and sees the generated image + prediction + confidence.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Model training | Python, PyTorch, torchvision, PIL, NumPy |
| Dataset | Malimg (25 malware families, ~9,000 grayscale PE images) |
| Backend API | FastAPI (Python) |
| Frontend | React |
| Environment | Google Colab (GPU) for training, local VSCode for backend/frontend |

> **Framework note:** Primary build is in **PyTorch** (senior requirement). A TensorFlow/Keras
> port of the model is planned as a final reinforcement exercise once the PyTorch version works end-to-end.

---

## Dataset Facts (verified, not assumed)

- **25 malware families** (classes), pre-split into `train` / `val` / `test`.
- Family names confirmed identical across all three splits (so labels are consistent).
- **5,957 training images.**
- **Heavy class imbalance:** smallest family (`Skintrim.N`) ~51 images, largest (`Allaple.A`) ~1,887.
  - Consequence: plain accuracy is misleading → we rely on **confusion matrix** and **per-class precision/recall**, and plan to use **class weights** in the loss function.
- **Image sizes vary** (e.g. 64×441, 384×445) → a **resize to 128×128** step is mandatory before the CNN.
- All images are single-channel grayscale (mode `L`).

> **Scope note:** A separate "benign" class was dropped for now (the available benign image dataset
> was 58 GB — impractical). Current scope is 25-family malware classification. A benign class can be
> added later as raw PE files converted with our own byte-to-image function.

---

## Pipeline (raw file → prediction)

1. **File ingestion** — user uploads a PE file (.exe / .dll) via the frontend.
2. **Byte extraction** — backend reads the file as a raw byte array (0–255).
3. **Image conversion** — bytes reshaped into a 2D grid, rendered as a grayscale image (width by file-size bucket, per Nataraj et al.).
4. **Preprocessing** — resize to 128×128, normalize pixels to [0,1].
5. **CNN inference** — model predicts one of 25 malware families + confidence.
6. **Result delivery** — prediction, confidence, and generated image returned to the frontend.

---

## Progress Log

### Day 1 — Data pipeline (IN PROGRESS)

**Done:**
- Colab environment set up (GPU runtime).
- Malimg dataset downloaded, uploaded to Google Drive, extracted into Colab.
- Explored dataset: confirmed 25 classes, matching splits, image counts per class, size variation. (See "Dataset Facts" above.)
- Wrote `build_samples(directory)` — walks the folders and returns a list of `(image_path, label_index)` pairs plus a `class_to_idx` mapping. **(written by me, line by line)**
- Started the `MalwareDataset` class (PyTorch `Dataset` subclass): `__init__`, `__len__`, `__getitem__`, plus the transform pipeline (Grayscale → Resize(128×128) → ToTensor).

**Currently doing:**
- Writing the `MalwareDataset` class line by line to fully understand each part.

**Next up (rest of Day 1):**
- Wrap datasets in `DataLoader`s (batching + shuffling).
- Build the CNN (`nn.Module`: Conv → ReLU → Pool blocks → Flatten → Linear layers).
- Write the training loop by hand (forward pass, loss, backprop, optimizer step).
- Get the model training end-to-end (even at mediocre accuracy — refine on Day 2).

---

## Roadmap (4-day sprint)

| Day | Goal |
|---|---|
| **Day 1** | Data pipeline + CNN + training loop running end-to-end (PyTorch). |
| **Day 2** | Train model to reasonable accuracy, save it; scaffold FastAPI backend with byte-to-image + `/predict` endpoint. |
| **Day 3** | React frontend — upload flow, image preview, prediction display — connected to backend. |
| **Day 4** | End-to-end testing with real files, bug fixes, UI polish, demo prep. (Stretch: TensorFlow port of the model, benign class.) |

---

## How to Run (will fill in as pieces are built)

- **Training:** _TODO_
- **Backend:** _TODO_
- **Frontend:** _TODO_

---

*Last updated: Day 1*