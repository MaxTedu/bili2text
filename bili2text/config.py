from pathlib import Path
import torch

TEMP_DIR = Path("assets/temp")
MODEL_DIR = Path("assets/models")
OUTPUT_DIR = Path("output")
MODEL_SIZE = "small"

def get_device_and_compute_type():
    if torch.cuda.is_available():
        return ("cuda", "float16")
    return ("cpu", "int8")

DEVICE, COMPUTE_TYPE = get_device_and_compute_type()