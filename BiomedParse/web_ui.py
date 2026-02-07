import os
import gc
import numpy as np
import torch
import torch.nn.functional as F
import hydra
from hydra import compose
from hydra.core.global_hydra import GlobalHydra
import gradio as gr
from utils import process_input, process_output, slice_nms
import time

# -----------------------------
# Postprocessing helpers (UNCHANGED)
# -----------------------------
def postprocess(model_outputs, object_existence, threshold=0.5, do_nms=True):
    if do_nms and model_outputs.shape[0] > 1:
        return slice_nms(
            model_outputs.sigmoid(),
            object_existence.sigmoid(),
            iou_threshold=0.5,
            score_threshold=threshold,
        )

    mask = (model_outputs.sigmoid()) * (
        object_existence.sigmoid() > threshold
    ).int().unsqueeze(-1).unsqueeze(-1)
    return mask


def merge_multiclass_masks(masks, ids):
    bg_mask = 0.5 * torch.ones_like(masks[0:1])
    keep_masks = torch.cat([bg_mask, masks], dim=0)
    class_mask = keep_masks.argmax(dim=0)

    id_map = {j + 1: int(ids[j]) for j in range(len(ids)) if j + 1 != int(ids[j])}
    if len(id_map) > 0:
        orig_mask = class_mask.clone()
        for j in id_map:
            class_mask[orig_mask == j] = id_map[j]

    return class_mask


# -----------------------------
# Color map (NEW)
# -----------------------------
def generate_color_map(class_ids):
    """
    Deterministic color map for class IDs.
    """
    np.random.seed(42)
    colors = {}
    for cid in class_ids:
        color = np.random.rand(3)
        color = color / np.linalg.norm(color)
        colors[cid] = color
    return colors


# -----------------------------
# Load model ONCE (UNCHANGED)
# -----------------------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

print("Torch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
print("Torch CUDA version:", torch.version.cuda)

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))

GlobalHydra.instance().clear()
hydra.initialize(config_path="configs", job_name="biomedparse_gradio")
cfg = compose(config_name="model/biomedparse_3D")

model = hydra.utils.instantiate(cfg.model, _convert_="object")
model.load_pretrained("BiomedParse/model_weights/biomedparse_v2.ckpt")
model.to(device).eval()
print("✅ Model loaded")

print("Model param device:", next(model.parameters()).device)
# -----------------------------
# Inference (CLI-EQUIVALENT)
# -----------------------------
def run_segmentation(file, prompt_text):
    # Load volume
    data = np.load(file.name, allow_pickle=True)
    volume = data["imgs"]

    # Parse text prompts EXACTLY like CLI
    text_prompts = {}
    for line in prompt_text.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            text_prompts[k.strip()] = v.strip()

    if len(text_prompts) == 0:
        raise gr.Error("Provide prompts as: `1: description` per line")

    text_prompts["instance_label"] = 0

    ids = [int(k) for k in text_prompts.keys() if k != "instance_label"]
    ids.sort()

    text = "[SEP]".join([text_prompts[str(i)] for i in ids])

    # Image preprocessing
    imgs, pad_width, padded_size, valid_axis = process_input(volume, 512)
    imgs = imgs.to(device).int()
    print("Input tensor device:", imgs.device)

    input_tensor = {
        "image": imgs.unsqueeze(0),
        "text": [text],
    }

    # -----------------------------
    # Inference with timing
    # -----------------------------
    start_time = time.perf_counter()

    with torch.no_grad():
        output = model(input_tensor, mode="eval", slice_batch_size=4)

    elapsed_time = time.perf_counter() - start_time

    mask_preds = output["predictions"]["pred_gmasks"]
    mask_preds = F.interpolate(
        mask_preds,
        size=(512, 512),
        mode="bicubic",
        align_corners=False,
        antialias=True,
    )

    mask_preds = postprocess(
        mask_preds,
        output["predictions"]["object_existence"]
    )

    mask_preds = merge_multiclass_masks(mask_preds, ids)
    mask_preds = process_output(mask_preds, pad_width, padded_size, valid_axis)

    if isinstance(mask_preds, torch.Tensor):
        mask_preds = mask_preds.cpu().numpy()

    # -----------------------------
    # Visualization (MULTI-CLASS COLORS)
    # -----------------------------
    nonzero = np.where(mask_preds.sum(axis=(1, 2)) > 0)[0]
    mid = nonzero[len(nonzero) // 2] if len(nonzero) else mask_preds.shape[0] // 2

    img = volume[mid]
    mask = mask_preds[mid]

    img_norm = (img - img.min()) / (img.max() - img.min() + 1e-6)
    img_rgb = np.stack([img_norm] * 3, axis=-1)

    overlay = img_rgb.copy()
    alpha = 0.6

    present_ids = np.unique(mask)
    present_ids = present_ids[present_ids != 0]

    color_map = generate_color_map(present_ids)

    for cls_id, color in color_map.items():
        overlay[mask == cls_id] = (
            alpha * color + (1 - alpha) * overlay[mask == cls_id]
        )

    # Cleanup
    del imgs, input_tensor, output, mask_preds
    gc.collect()
    torch.cuda.empty_cache()

    return img_norm, overlay, f"Inference Time: {elapsed_time:.2f} seconds"



# -----------------------------
# Gradio UI
# -----------------------------
with gr.Blocks(title="BiomedParse – Faithful Inference UI") as ui:
    gr.Markdown("## 🧠 BiomedParse – Text-guided 3D Segmentation (CLI-Equivalent)")

    with gr.Row():
        with gr.Column():
            file_input = gr.File(label="Upload NPZ volume", file_types=[".npz"])
            prompt = gr.Textbox(
                label="Text prompts (one per line)",
                lines=10,
                value=(
                    "1: CT imaging of the spleen within the abdomen\n"
                    "2: Presence of the right kidney detected in abdominal CT images\n"
                    "3: Abdominal CT showing the left kidney\n"
                    "4: CT scan of the liver in the abdominal region"
                ),
            )
            run_btn = gr.Button("Run Segmentation")

        with gr.Column():
            orig_out = gr.Image(label="Original Slice", height=512)
            seg_out = gr.Image(label="Multi-class Segmentation Overlay", height=512)
            time_out = gr.Textbox(label="Segmentation Time", interactive=False)

    run_btn.click(
        run_segmentation,
        inputs=[file_input, prompt],
        outputs=[orig_out, seg_out, time_out],
    )

ui.launch(server_name="0.0.0.0", server_port=7861)
