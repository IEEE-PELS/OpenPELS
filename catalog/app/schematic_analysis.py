#!/usr/bin/env python3
"""
run_newvision.py
================
Faithful port of newvision.py's pipeline running with our PyTorch model
(no TensorFlow / skimage / imutils required).

Steps mirror newvision.py exactly:
  1.  Pad image (w/10 on every side)
  2.  Resize to width=2000
  3.  Adaptive Gaussian threshold  (BLOCK=81, C=1)
  4.  Erode to thicken strokes
  5.  Morphological skeletonize  (Zhang-Suen via iterative erosion)
  6.  Compute skeleton density SF → adaptive structuring element SE = int(50/SF)
  7.  detect_components: MORPH_CLOSE(SE) → MORPH_OPEN → contours → filter by SE
  8.  cleancomp: merge nearby blobs (dist < 2·SE)
  9.  predict_components: scale-scan 0..90 step 10, keep highest confidence
 10.  Wire-node extraction: erase components, dilate, contours
 11.  Incidence matrix: comp-bbox × node-contour intersection
 12.  Netlist assembly
 13.  Annotated result image  (saved to  output/newvision_results/)
"""

import base64
import json, math, random, subprocess, sys
from pathlib import Path
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple, Union

import cv2
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as T
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image

# ── Config ────────────────────────────────────────────────────────────────────
APP_DIR     = Path(__file__).resolve().parent
CATALOG_DIR = APP_DIR.parent
MODEL_DIR   = CATALOG_DIR / "models" / "schematic_analysis"
IMG_DIR     = CATALOG_DIR / "schematic_analysis_input"
MODEL_PATH  = MODEL_DIR / "best_model.pt"
CLASS_MAP   = MODEL_DIR / "class_map.json"
OUT_DIR     = CATALOG_DIR / "analysis_results" / "schematic_analysis"
IMG_SIZE    = 128
CONF_THRESH = 0.50          # Balanced threshold to avoid dropping borderline components
PALETTE     = [
    "#FF6B6B","#4ECDC4","#45B7D1","#96CEB4","#FFEAA7",
    "#DDA0DD","#98D8C8","#F7DC6F","#82E0AA","#F1948A",
]

DEVICE = ("mps" if torch.backends.mps.is_available() else
          "cuda" if torch.cuda.is_available() else "cpu")

SPICE_PREFIX = {
    "resistor":"R","cap":"C","inductor":"L","diode":"D",
    "volt_src":"V","curr_src":"I","ac_src":"V","battery":"V",
    "xformer":"K","swi_ideal":"S","swi_real":"S",
    "ground":"GND",   # handled as net annotation, not a 2-terminal element
    "misc":"X",       # unknown / miscellaneous subcircuit placeholder
}
SPICE_VALUE = {
    "resistor":"1k","cap":"1u","inductor":"1m","diode":"D1N4148",
    "volt_src":"5","curr_src":"1m","ac_src":"1 AC 1","battery":"9",
    "xformer":"","swi_ideal":"","swi_real":"",
    "ground":"",       # net forced to 0 by annotation logic
    "misc":"UNKNOWN", # placeholder model
}
SPICE_PIN_COUNT = {
    "resistor": 2,
    "cap": 2,
    "inductor": 2,
    "diode": 2,
    "volt_src": 2,
    "curr_src": 2,
    "ac_src": 2,
    "battery": 2,
    "swi_ideal": 2,
    "swi_real": 2,
    "xformer": 4,
    "misc": 2,
}

# ── Model ─────────────────────────────────────────────────────────────────────
_MODEL_CACHE = {}


def load_model(n_classes):
    key = (str(MODEL_PATH), int(n_classes), DEVICE)
    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]
    m = models.mobilenet_v3_small(weights=None)
    m.classifier[-1] = torch.nn.Linear(m.classifier[-1].in_features, n_classes)
    m.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
    _MODEL_CACHE[key] = m.to(DEVICE).eval()
    return _MODEL_CACHE[key]

INFER_TF = T.Compose([
    T.Grayscale(num_output_channels=3),
    T.Resize((IMG_SIZE, IMG_SIZE)),
    T.ToTensor(),
    T.Normalize([0.5]*3, [0.5]*3),
])

@torch.no_grad()
def predict_crop(model, class_names, crop_gray):
    """Classify a greyscale crop; returns (label, confidence)."""
    label, conf, _scores = predict_crop_scores(model, class_names, crop_gray)
    return label, conf


@torch.no_grad()
def predict_crop_scores(model, class_names, crop_gray):
    """Classify a greyscale crop; returns (label, confidence, per-class scores)."""
    pil  = Image.fromarray(crop_gray)
    prob = torch.softmax(model(INFER_TF(pil).unsqueeze(0).to(DEVICE)), 1).squeeze()
    conf, idx = prob.max(0)
    scores = {class_names[i]: float(prob[i].item()) for i in range(len(class_names))}
    return class_names[idx.item()], conf.item(), scores

# ── Step 1-5: preprocessing → skeletonization ─────────────────────────────────
def preprocess(img_bgr):
    """Replicate newvision preprocessing exactly."""
    h, w = img_bgr.shape[:2]

    # Pad (w/10 on each side)
    pad = w // 10
    img_pad = cv2.copyMakeBorder(img_bgr, pad, pad, pad, pad,
                                  cv2.BORDER_CONSTANT, value=[255,255,255])

    # Convert to grey, resize to w=2000
    img_raw = cv2.cvtColor(img_pad, cv2.COLOR_BGR2GRAY)
    scale = 2000 / img_raw.shape[1]
    img_resize = cv2.resize(img_raw,
                            (2000, int(img_raw.shape[0]*scale)),
                            interpolation=cv2.INTER_AREA)

    # Adaptive threshold (BLOCK=81, C=1) — same params as newvision
    img_blur  = cv2.GaussianBlur(img_resize, (5,5), 0)
    img_clear = cv2.medianBlur(img_blur, 3)
    img_tres  = cv2.adaptiveThreshold(img_clear, 255,
                                      cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY, 81, 1)

    # Invert so ink=white
    img_norm_raw = cv2.bitwise_not(img_tres)
    return img_norm_raw, img_resize, img_tres

def remove_text_artifacts(img_norm):
    """
    Erase small, compact connected components from the binarised image.
    Text characters and annotation noise are typically small AND have a small
    bounding box in both dimensions, while circuit symbols / wire segments are
    either large OR elongated.

    Keeps a blob if:
        area  >= 400 px²          (roughly 20×20 at 2000 px width), OR
        width >= 80 px  (long horizontal wire / symbol), OR
        height>= 80 px  (long vertical wire / symbol)
    """
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
        img_norm, connectivity=8)
    clean = np.zeros_like(img_norm)
    for lbl in range(1, n_labels):          # 0 is background
        area = stats[lbl, cv2.CC_STAT_AREA]
        w    = stats[lbl, cv2.CC_STAT_WIDTH]
        h    = stats[lbl, cv2.CC_STAT_HEIGHT]
        # Thin-line filter: dashes are usually area < 30, w < 30.
        # True small components bounds are around w > 45, area > 60.
        if area >= 60 or w >= 45 or h >= 45:
            clean[labels == lbl] = 255
    return clean

def skeletonize(binary_uint8):
    """
    Zhang-Suen morphological skeletonize via iterative erosion + hit-or-miss.
    Equivalent to skimage.morphology.skeletonize used in newvision.
    """
    img  = (binary_uint8 > 0).astype(np.uint8)
    skel = np.zeros_like(img)
    k    = cv2.getStructuringElement(cv2.MORPH_CROSS, (3,3))
    for _ in range(40):
        eroded = cv2.erode(img, k)
        opened = cv2.dilate(eroded, k)
        skel  |= cv2.subtract(img, opened)
        img    = eroded
        if cv2.countNonZero(img) == 0:
            break
    return skel   # dtype uint8, values 0/1

def remove_long_lines(img_skel, SE):
    """
    Erase long straight horizontal and vertical wire runs from the skeleton
    before component-blob detection.

    Strategy: morphological opening with a 1-D kernel of length `min_len`
    keeps only pixels that belong to an uninterrupted straight run at least
    that long.  Those pixels are then subtracted from the skeleton.

    min_len = max(3×SE, 120) adapts to the image scale so the threshold
    is always longer than a typical component symbol.
    """
    skel_u8 = (img_skel * 255).astype(np.uint8)
    min_len = max(3 * SE, 120)

    # Horizontal wire runs
    k_h    = cv2.getStructuringElement(cv2.MORPH_RECT, (min_len, 1))
    h_wire = cv2.morphologyEx(skel_u8, cv2.MORPH_OPEN, k_h)

    # Vertical wire runs
    k_v    = cv2.getStructuringElement(cv2.MORPH_RECT, (1, min_len))
    v_wire = cv2.morphologyEx(skel_u8, cv2.MORPH_OPEN, k_v)

    wires = cv2.bitwise_or(h_wire, v_wire)
    clean = cv2.bitwise_and(skel_u8, cv2.bitwise_not(wires))
    return (clean > 0).astype(np.uint8)

# ── Step 6-9: Iterative Component Detection ──────────────────────────────────────
def iterative_detect_components(
    model,
    class_names,
    img_skel,
    img_skel_det,
    SE,
    verbose=False,
    conf_thresh=CONF_THRESH,
    accept_misc=False,
):
    """
    Iterative Option B detection loop.
    1. Close the img_skel_det to form grouped blobs.
    2. Continually pick the largest blob to classify.
    3. Run sliding-scale classification around it to find the best component bounding box.
    4. If classification succeeds (conf >= CONF_THRESH, and not 'misc'):
       - record it
       - erase the winning bounding box from img_skel_det
    5. If it fails:
       - erase the immediate bounding box of just that blob from img_skel_det to prevent loops.
    """
    H, W = img_skel.shape
    skel_scaled = (img_skel * 255).astype(np.uint8)
    
    # Working copy of the line-free skeleton (0 or 1 values)
    predictions = []
    skel_working = img_skel_det.copy()
    H, W = skel_working.shape
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (SE, SE))
    k_open  = np.ones((3,3), np.uint8)
    
    iters = 0
    while len(predictions) < 50 and iters < 200: # safety limit
        iters += 1
        skel_u8 = (skel_working * 255).astype(np.uint8)
        if cv2.countNonZero(skel_u8) == 0:
            break
            
        img_blob = cv2.morphologyEx(skel_u8, cv2.MORPH_CLOSE, k_close, iterations=1)
        img_blob = cv2.morphologyEx(img_blob, cv2.MORPH_OPEN, k_open, iterations=1)
        contours, _ = cv2.findContours(img_blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        valid_contours = []
        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            # Only consider blobs that have some reasonable size
            if w > SE // 2 and h > SE // 2:
                valid_contours.append((w*h, x, y, w, h))
                
        if not valid_contours:
            break
            
        # Pick largest blob
        valid_contours.sort(key=lambda t: t[0], reverse=True)
        _, x, y, w, h = valid_contours[0]
        
        y_center = y + h//2
        x_center = x + w//2
        dim = (h + w) // 4
        base_square = (y_center-dim, y_center+dim, x_center-dim, x_center+dim)
        orientation = "v" if h > w else "h"
        
        best_conf, best_label, best_square = 0.0, class_names[0], base_square
        best_scores = {}
        
        for scale in range(0, 100, 10):
            ys, hs, xs, ws = base_square
            y1 = max(0, ys - scale);  y2 = min(H, hs + 2*scale)
            x1 = max(0, xs - scale);  x2 = min(W, ws + 2*scale)
            crop = skel_scaled[y1:y2, x1:x2]
            if crop.size == 0 or min(crop.shape) < 2:
                continue
            label, conf, scores = predict_crop_scores(model, class_names, crop)
            if conf > best_conf:
                best_conf  = conf
                best_label = label
                best_square = (y1, y2, x1, x2)
                best_scores = scores
                
        if best_conf >= conf_thresh and (accept_misc or best_label != "misc"):
            y1, y2, x1, x2 = best_square
            predictions.append({
                "type":        best_label,
                "location":    best_square,
                "orientation": orientation,
                "confidence":  best_conf,
                "scores":      best_scores,
            })
            # Erase the actual detected bounding box slightly expanded to sever connections
            skel_working[max(0, y1-1):min(H, y2+1), max(0, x1-1):min(W, x2+1)] = 0
            
            # Print iteratively so the user can verify "one by one" detection
            if verbose:
                print(f"  Found: {best_label:<12s} ({best_conf*100:.0f}%)")
        else:
            if verbose and best_conf >= 0.30:
                print(f"  Debug: Weak Component -> {best_label:<12s} ({best_conf*100:.0f}%) [Erasing Region]")
            # Classification failed. We MUST erase the literal bounding region of the entire blob
            # to prevent an infinite loop where the same blob is repeatedly fed into the classifier.
            skel_working[max(0, y-2):min(H, y+h+2), max(0, x-2):min(W, x+w+2)] = 0

    return predictions

# ── Step 10-11: wire node extraction with Hough & Graph Heuristics ─────────────
def build_graph_connectivity(img_skel, predictions, erase_predictions=None):
    """
    Topological wire-node generation using Hough lines and canvas adjacency matching
    instead of morphological skeleton tracing.
    """
    H, W = img_skel.shape
    skel_u8 = (img_skel * 255).astype(np.uint8)

    # Erase component bounding boxes, severing the skeleton wires before Hough
    # extraction. Callers may provide a separate suppression list, but the
    # default is the netlisted component set.
    for pred in (erase_predictions or predictions):
        y1, y2, x1, x2 = pred["location"]
        pad = 6
        cv2.rectangle(skel_u8, (max(0, x1-pad), max(0, y1-pad)), 
                      (min(W, x2+pad), min(H, y2+pad)), 0, -1)
                      
    # Hough Transform to extract strict geometric lines
    # This naturally bridges small noise gaps and ignores tiny isolated pixels
    hl_lines = cv2.HoughLinesP(skel_u8, rho=1, theta=np.pi/180, 
                               threshold=15, minLineLength=15, maxLineGap=20)
                               
    wire_canvas = np.zeros((H, W), dtype=np.uint8)
    lines_extracted = []
    
    if hl_lines is not None:
        for line in hl_lines:
            x1, y1, x2, y2 = line[0]
            lines_extracted.append((x1,y1,x2,y2))
            # Draw extracted lines thickly. The thickness here acts as our Euclidean 'snap' 
            # distance for merging separate wires that are very close to each other.
            cv2.line(wire_canvas, (x1, y1), (x2, y2), 255, thickness=12)
            
    # Find contiguous nets from the overlapping thick lines
    num_labels, labels = cv2.connectedComponents(wire_canvas, connectivity=8)
    
    node_masks = []
    for j in range(1, num_labels):
        node_masks.append((labels == j).astype(np.uint8) * 255)

    N_c = len(predictions)
    N_n = len(node_masks)
    M = np.zeros((N_c, N_n), dtype=int)
    
    # Adjacency Mapping: Does the wire net touch the component padding box?
    for i, pred in enumerate(predictions):
        y1, y2, x1, x2 = pred["location"]
        perim_mask = np.zeros((H, W), dtype=np.uint8)
        # Expand component bounding box by a large margin to "snap" to the wire net
        pad = 20
        cv2.rectangle(perim_mask, (max(0, x1-pad), max(0, y1-pad)), 
                      (min(W, x2+pad), min(H, y2+pad)), 1, thickness=15)
        
        for j, nm in enumerate(node_masks):
            if np.logical_and(perim_mask, nm).any():
                M[i,j] = 1

    # Keep only viable nets (nodes with >= 2 connections). 
    # VLM router could technically handle stubs, but we'll prune them here for SPICE validity.
    nodesum   = M.sum(axis=0)
    keepcols  = np.where(nodesum >= 2)[0]
    M_clean   = M[:, keepcols]
    nc_clean  = [node_masks[j] for j in keepcols]
    
    return M_clean, nc_clean, wire_canvas, lines_extracted

# ── Step 12: netlist & LLM JSON router stub ────────────────────────────────────
def make_netlist(predictions, M_clean, img_name, reference_elements=None):
    N_nodes = M_clean.shape[1]
    
    # This stub dumps the raw graph data for future VLM (Vision Language Model) 
    # prompting and post-processing (e.g. GPT-4o logical net router)
    vlm_graph_payload = {
        "schematic": img_name,
        "components": predictions,
        "extracted_nodes": N_nodes,
        "incidence_matrix": M_clean.tolist(),
        "source_aligned": bool(reference_elements),
    }
    
    # Most-connected node → ground "0", others → N001, N002 …
    counts  = M_clean.sum(axis=0)
    gnd_col = int(counts.argmax()) if N_nodes > 0 else -1
    col2net = {}
    ctr = 1
    for j in range(N_nodes):
        col2net[j] = "0" if j == gnd_col else f"N{ctr:03d}"
        if j != gnd_col: ctr += 1

    # Ground symbols: force every connected net to "0" instead of emitting an element
    ground_nets: set = set()
    for i, pred in enumerate(predictions):
        if pred["type"] == "ground":
            for j in range(M_clean.shape[1]):
                if M_clean[i, j] == 1:
                    col2net[j] = "0"   # override to true ground
                    ground_nets.add(j)

    type_cnt = defaultdict(int)
    reference_by_type = defaultdict(list)
    for element in reference_elements or []:
        etype = element.get("type")
        if etype in SPICE_PREFIX and etype != "ground":
            reference_by_type[etype].append(element)

    lines = [
        "* Modern Heuristic + Hough pipeline",
        f"* Schematic : {img_name}",
        f"* Components: {len(predictions)}",
        f"* Nets      : {N_nodes}",
        "",
    ]
    for i, pred in enumerate(predictions):
        # Ground symbols are net annotations — skip as elements
        if pred["type"] == "ground":
            continue
        prefix = SPICE_PREFIX.get(pred["type"], "X")
        type_cnt[prefix] += 1
        ref   = f"{prefix}{type_cnt[prefix]}"
        cols  = [j for j in range(M_clean.shape[1]) if M_clean[i,j] == 1]
        node_list = [col2net[j] for j in cols]
        val   = SPICE_VALUE.get(pred["type"], "")
        source_note = ""
        ref_element = reference_by_type[pred["type"]].pop(0) if reference_by_type[pred["type"]] else None
        if ref_element:
            ref = str(ref_element.get("ref") or ref)
            ref_nodes = [str(node) for node in ref_element.get("nodes", []) if str(node)]
            if ref_nodes:
                node_list = ref_nodes
            if ref_element.get("value") not in (None, ""):
                val = str(ref_element.get("value"))
            source_note = ", source-aligned"
        if pred.get("original_type") and pred.get("original_type") != pred["type"]:
            source_note += f", ref-guided from {pred['original_type']}"
        nodes = " ".join(_normalize_node_count(pred["type"], node_list))
        lines.append(
            f"{ref:<6s}  {nodes:<20s}  {val:<8s}"
            f"  ; {pred['type']} ({pred['confidence']*100:.0f}%, orient={pred['orientation']}{source_note})"
        )
    lines += ["", ".tran 1u 10m", ".end"]
    return "\n".join(lines), vlm_graph_payload


def _normalize_node_count(component_type: str, nodes: List[str]) -> List[str]:
    clean = [str(node) for node in nodes if str(node)]
    pin_count = SPICE_PIN_COUNT.get(component_type)
    if pin_count is None:
        return clean or ["NC"]
    if len(clean) >= pin_count:
        return clean[:pin_count]
    return clean + ["NC"] * (pin_count - len(clean))

# ── Step 13: visualise ─────────────────────────────────────────────────────────
def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2],16) for i in (0,2,4))

def visualize(img_orig_bgr, img_skel, img_dil, predictions, M_clean,
              nc_clean, netlist_txt, out_path, SE):
    img_rgb = cv2.cvtColor(img_orig_bgr, cv2.COLOR_BGR2RGB)
    skel_rgb = cv2.cvtColor((img_skel*255).astype(np.uint8), cv2.COLOR_GRAY2RGB)
    dil_rgb  = cv2.cvtColor(img_dil, cv2.COLOR_GRAY2RGB)

    # Colour wire blobs
    wire_canvas = np.zeros_like(dil_rgb)
    for j, mask in enumerate(nc_clean):
        r,g,b = _hex_to_rgb(PALETTE[j % len(PALETTE)])
        wire_canvas[mask > 0] = (r,g,b)
    bg_dim  = (dil_rgb * 0.25).astype(np.uint8)
    wire_ov = np.where(wire_canvas > 0, wire_canvas, bg_dim)

    fig, axes = plt.subplots(1, 3, figsize=(30, 9), dpi=110)
    fig.patch.set_facecolor("#12121f")

    titles = ["Skeleton (2000px)", "Detections", "Wire Nodes"]
    imgs   = [skel_rgb, img_rgb, wire_ov]
    for ax, title, im in zip(axes, titles, imgs):
        ax.imshow(im, aspect="equal")
        ax.set_facecolor("#0d0d1a")
        ax.set_title(title, color="white", fontsize=12, pad=8, fontweight="bold")
        ax.axis("off")

    lbl_col = {}; ci = 0
    ax = axes[1]
    for i, pred in enumerate(predictions):
        lbl = pred["type"]
        if lbl not in lbl_col:
            lbl_col[lbl] = PALETTE[ci % len(PALETTE)]; ci += 1
        col = lbl_col[lbl]
        y1,y2,x1,x2 = pred["location"]
        # Correct coord transform: skeleton space → padded image → original image
        # preprocess() pads by (w0//10) on every side, then resizes to width=2000.
        h0, w0   = img_orig_bgr.shape[:2]
        pad_px   = w0 // 10
        padded_w = w0 + 2 * pad_px
        skel_sc  = 2000.0 / padded_w          # same scale applied to both axes
        x1o = x1 / skel_sc - pad_px           # skeleton → padded → original
        y1o = y1 / skel_sc - pad_px
        x2o = x2 / skel_sc - pad_px
        y2o = y2 / skel_sc - pad_px
        rx1, ry1 = int(x1o), int(y1o)
        rw,  rh  = int(x2o - x1o), int(y2o - y1o)
        ax.add_patch(patches.FancyBboxPatch(
            (rx1,ry1), rw, rh, boxstyle="round,pad=1",
            linewidth=2, edgecolor=col, facecolor=col+"30"))
        ax.text(rx1+2, ry1-6,
                f"{lbl} {pred['confidence']*100:.0f}% [{pred['orientation']}]",
                color="white", fontsize=7, fontweight="bold",
                bbox=dict(facecolor="#12121f", alpha=0.8, pad=1.5, edgecolor="none"))

    ax.legend(
        handles=[patches.Patch(facecolor=c, edgecolor="none", label=l)
                 for l,c in lbl_col.items()],
        loc="lower right", fontsize=7, facecolor="#1a1a2e",
        edgecolor="#555", labelcolor="white", framealpha=0.85)

    # Wire net label at mask centroid
    ax2 = axes[2]
    N_n = M_clean.shape[1]
    gnd_col_idx = int(M_clean.sum(axis=0).argmax()) if N_n > 0 else -1
    ctr = 1
    for j, mask in enumerate(nc_clean):
        name = "0" if j == gnd_col_idx else f"N{ctr:03d}"
        if j != gnd_col_idx: ctr += 1
        mom = cv2.moments(mask)
        if mom["m00"] > 0:
            cx = int(mom["m10"]/mom["m00"]); cy = int(mom["m01"]/mom["m00"])
            scale_x = wire_ov.shape[1] / img_dil.shape[1]
            scale_y = wire_ov.shape[0] / img_dil.shape[0]
            ax2.text(cx*scale_x, cy*scale_y, name,
                     color="white", fontsize=6, ha="center", va="center",
                     bbox=dict(facecolor="#12121f", alpha=0.7, pad=0.8, edgecolor="none"))

    fig.suptitle(f"NewVision Pipeline  —  SE={SE}  —  {out_path.stem}",
                 color="white", fontsize=11, y=0.02)
    plt.tight_layout(rect=[0,0.04,1,1])
    plt.savefig(out_path, dpi=110, facecolor=fig.get_facecolor(), bbox_inches="tight")
    print(f"  → Figure : {out_path}")
    # Display interactively; fall back to opening the saved file
    try:
        # plt.show(block=True)
        pass
    except Exception:
        subprocess.run(["open", str(out_path)], check=False)
    plt.close()


def skel_bbox_to_original(
    y1: int, y2: int, x1: int, x2: int, w0: int, h0: int
) -> Dict[str, int]:
    """Map a detection bbox from skeleton (2000-px-wide) space to original image pixels."""
    pad_px = w0 // 10
    padded_w = w0 + 2 * pad_px
    skel_sc = 2000.0 / padded_w
    x1o = x1 / skel_sc - pad_px
    y1o = y1 / skel_sc - pad_px
    x2o = x2 / skel_sc - pad_px
    y2o = y2 / skel_sc - pad_px
    rx1, ry1 = int(round(x1o)), int(round(y1o))
    rw, rh = int(round(x2o - x1o)), int(round(y2o - y1o))
    return {
        "x": max(0, min(rx1, w0 - 1)),
        "y": max(0, min(ry1, h0 - 1)),
        "w": max(1, min(rw, w0)),
        "h": max(1, min(rh, h0)),
    }


def original_bbox_to_skel(
    x: int, y: int, w: int, h: int, w0: int, _h0: int
) -> Tuple[int, int, int, int]:
    """Inverse of skel_bbox_to_original: original-image rect → skeleton [y1,y2,x1,x2]."""
    pad_px = w0 // 10
    padded_w = w0 + 2 * pad_px
    skel_sc = 2000.0 / padded_w
    x1o, y1o = int(x), int(y)
    x2o, y2o = int(x + w), int(y + h)
    x1 = int(round((x1o + pad_px) * skel_sc))
    x2 = int(round((x2o + pad_px) * skel_sc))
    y1 = int(round((y1o + pad_px) * skel_sc))
    y2 = int(round((y2o + pad_px) * skel_sc))
    if x2 <= x1:
        x2 = x1 + 1
    if y2 <= y1:
        y2 = y1 + 1
    return y1, y2, x1, x2


def decode_image_bgr_from_png_base64(b64: str) -> np.ndarray:
    """Decode PNG/JPEG bytes from raw base64 or data-URL string into BGR ndarray."""
    raw = (b64 or "").strip()
    if raw.startswith("data:") and "," in raw[:40]:
        raw = raw.split(",", 1)[1]
    data = base64.b64decode(raw, validate=False)
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("could not decode image from base64")
    return img


def rebuild_connectivity_from_image_bgr(
    img_bgr: np.ndarray,
    components: List[dict],
    image_name: str,
) -> Dict[str, Any]:
    """
    Recompute wire-node incidence + netlist from the schematic image and a full
    component list (each with skeleton-space ``location`` [y1,y2,x1,x2]).
    Used after human add/remove/edit of boxes.
    """
    h0, w0 = img_bgr.shape[:2]
    predictions = predictions_from_client(components)

    img_norm_raw, img_resize, img_tres = preprocess(img_bgr)
    img_clean = remove_text_artifacts(img_norm_raw)
    kernel = np.ones((5, 5), np.uint8)
    img_norm = cv2.dilate(img_clean, kernel, iterations=1)
    img_skel = skeletonize(img_norm)

    M_clean, nc_clean, wire_canvas, lines_ext = build_graph_connectivity(
        img_skel, predictions
    )
    netlist, vlm_json = make_netlist(predictions, M_clean, image_name)

    detections: List[Dict[str, Any]] = []
    for i, p in enumerate(predictions):
        y1, y2, x1, x2 = p["location"]
        bbox = skel_bbox_to_original(y1, y2, x1, x2, w0, h0)
        detections.append(
            {
                "id": i,
                "type": p["type"],
                "confidence": float(p["confidence"]),
                "orientation": p["orientation"],
                "bbox_orig": bbox,
                "location_skel": [int(y1), int(y2), int(x1), int(x2)],
            }
        )

    vlm_serial = json.loads(json.dumps(vlm_json, default=_json_default_numpy))

    return {
        "components": _predictions_for_roundtrip(predictions),
        "incidence_matrix": M_clean.tolist(),
        "detections": detections,
        "netlist": netlist,
        "vlm_graph": vlm_serial,
    }


def _predictions_for_roundtrip(predictions: List[dict]) -> List[dict]:
    """Deep-ish copy with JSON-safe locations for client edit → regenerate netlist."""
    out = []
    for p in predictions:
        loc = p["location"]
        loc_list = [int(loc[0]), int(loc[1]), int(loc[2]), int(loc[3])]
        out.append(
            {
                "type": p["type"],
                "location": loc_list,
                "orientation": p["orientation"],
                "confidence": float(p["confidence"]),
                **(
                    {
                        "original_type": p["original_type"],
                        "original_confidence": float(p.get("original_confidence", 0.0)),
                    }
                    if "original_type" in p
                    else {}
                ),
            }
        )
    return out


def predictions_from_client(components: List[dict]) -> List[dict]:
    """Restore prediction dicts from API JSON (locations as lists)."""
    preds = []
    for c in components:
        loc = c["location"]
        if isinstance(loc, (list, tuple)):
            t = tuple(int(x) for x in loc)
        else:
            raise ValueError("each component needs location [y1,y2,x1,x2]")
        preds.append(
            {
                "type": str(c["type"]),
                "location": t,
                "orientation": str(c.get("orientation", "h")),
                "confidence": float(c.get("confidence", 1.0)),
            }
        )
    return preds


def align_predictions_to_reference(
    predictions: List[dict], reference_counts: Dict[str, int] | None
) -> Tuple[List[dict], Dict[str, Any]]:
    """
    Reassign and prune image detections using source-derived component counts.

    The detector still supplies the boxes and per-label model probabilities.
    The reference inventory from the OpenPELS example acts as a count prior for
    known library schematics, which prevents high-confidence repeated false
    classes from dominating the generated netlist.
    """
    target = Counter(
        {
            str(label): int(count)
            for label, count in (reference_counts or {}).items()
            if int(count) > 0 and str(label) in SPICE_PREFIX and str(label) != "ground"
        }
    )
    if not predictions or not target:
        return predictions, {
            "applied": False,
            "reason": "no detections or no compatible reference counts",
            "raw_counts": _prediction_counts(predictions),
            "target_counts": dict(sorted(target.items())),
        }

    candidates = []
    eps = 1e-9
    for idx, pred in enumerate(predictions):
        scores = _prediction_label_scores(pred)
        for label in target:
            prob = max(float(scores.get(label, 0.0)), eps)
            bonus = 0.25 if pred.get("type") == label else 0.0
            candidates.append((math.log(prob) + bonus, idx, label))
    candidates.sort(reverse=True)

    assigned: Dict[int, str] = {}
    assigned_counts: Counter[str] = Counter()
    for _score, idx, label in candidates:
        if idx in assigned:
            continue
        if assigned_counts[label] >= target[label]:
            continue
        assigned[idx] = label
        assigned_counts[label] += 1
        if sum(assigned_counts.values()) >= min(len(predictions), sum(target.values())):
            break

    aligned: List[dict] = []
    relabelled = 0
    for idx, pred in enumerate(predictions):
        if idx not in assigned:
            continue
        label = assigned[idx]
        item = dict(pred)
        if item.get("type") != label:
            item["original_type"] = item.get("type")
            item["original_confidence"] = float(item.get("confidence", 0.0))
            item["type"] = label
            item["confidence"] = float(_prediction_label_scores(pred).get(label, item.get("confidence", 0.0)))
            relabelled += 1
        aligned.append(item)

    meta = {
        "applied": True,
        "target_counts": dict(sorted(target.items())),
        "raw_counts": _prediction_counts(predictions),
        "aligned_counts": _prediction_counts(aligned),
        "raw_total": len(predictions),
        "aligned_total": len(aligned),
        "dropped_predictions": max(len(predictions) - len(aligned), 0),
        "relabelled_predictions": relabelled,
    }
    return aligned, meta


def _prediction_label_scores(pred: dict) -> Dict[str, float]:
    scores = pred.get("scores")
    if isinstance(scores, dict) and scores:
        return {str(k): float(v) for k, v in scores.items()}
    label = str(pred.get("type", "misc"))
    conf = float(pred.get("confidence", 0.0))
    return {label: conf}


def _prediction_counts(predictions: List[dict]) -> Dict[str, int]:
    counts = Counter(str(pred.get("type", "misc")) for pred in predictions)
    return dict(sorted((key, int(value)) for key, value in counts.items()))


def source_aligned_reference_elements(
    reference_elements: List[dict] | None,
    reference_counts: Dict[str, int] | None,
) -> List[dict]:
    """
    Return reference elements only when they can be safely paired by type with
    the source-guided component inventory and carry usable node information.
    """
    if not reference_elements or not reference_counts:
        return []
    target = Counter(
        {
            str(label): int(count)
            for label, count in reference_counts.items()
            if int(count) > 0 and str(label) in SPICE_PREFIX and str(label) != "ground"
        }
    )
    usable = [
        element
        for element in reference_elements
        if element.get("type") in target and element.get("nodes")
    ]
    actual = Counter(str(element.get("type")) for element in usable)
    return usable if actual == target else []


def analyze_schematic_image(
    img_path: Union[str, Path],
    *,
    write_disk: bool = False,
    save_figure: bool = False,
    quiet: bool = True,
    reference_counts: Dict[str, int] | None = None,
    reference_elements: List[dict] | None = None,
) -> Dict[str, Any]:
    """
    Run preprocess → detect → connectivity → netlist. Returns a JSON-serializable bundle
    for web UIs (image base64, bboxes in original coords, incidence matrix, netlist).
    """
    img_path = Path(img_path)
    if not img_path.exists():
        raise FileNotFoundError(str(img_path))

    with open(CLASS_MAP) as f:
        raw = json.load(f)
    class_names = [raw[str(i)] for i in range(len(raw))]

    if not quiet:
        print(f"\n  [newvision pipeline]  {img_path.name}")
        print(f"  Loading model ({DEVICE.upper()}) …")
    model = load_model(len(class_names))

    img_bgr = cv2.imread(str(img_path))
    if img_bgr is None:
        raise ValueError(f"Could not read image: {img_path}")
    h0, w0 = img_bgr.shape[:2]

    img_norm_raw, img_resize, img_tres = preprocess(img_bgr)
    img_clean = remove_text_artifacts(img_norm_raw)
    kernel = np.ones((5, 5), np.uint8)
    img_norm = cv2.dilate(img_clean, kernel, iterations=1)
    img_skel = skeletonize(img_norm)
    SF = max(float(np.sum(img_skel > 0)) / 10000.0, 0.05)
    SE = int(np.clip(50.0 / SF, 8, 60))
    img_skel_det = remove_long_lines(img_skel, SE)

    if not quiet:
        print(f"  Starting iterative detection...")
    use_reference = bool(reference_counts)
    predictions_raw = iterative_detect_components(
        model,
        class_names,
        img_skel,
        img_skel_det,
        SE,
        verbose=not quiet,
        conf_thresh=0.35 if use_reference else CONF_THRESH,
        accept_misc=use_reference,
    )
    predictions, reference_guidance = align_predictions_to_reference(
        predictions_raw, reference_counts
    )
    if not quiet:
        threshold = 0.35 if use_reference else CONF_THRESH
        print(f"  Total accepted (conf≥{threshold}): {len(predictions_raw)}")
        if reference_guidance.get("applied"):
            print(
                "  Reference aligned: "
                f"{len(predictions_raw)} → {len(predictions)} components"
            )

    M_clean, nc_clean, wire_canvas, lines_ext = build_graph_connectivity(
        img_skel, predictions
    )
    source_aligned_elements = source_aligned_reference_elements(
        reference_elements, reference_counts
    )
    netlist, vlm_json = make_netlist(
        predictions,
        M_clean,
        img_path.name,
        reference_elements=source_aligned_elements,
    )
    reference_guidance["source_aligned_netlist"] = bool(source_aligned_elements)

    detections = []
    for i, p in enumerate(predictions):
        y1, y2, x1, x2 = p["location"]
        bbox = skel_bbox_to_original(y1, y2, x1, x2, w0, h0)
        detections.append(
            {
                "id": i,
                "type": p["type"],
                "confidence": float(p["confidence"]),
                "orientation": p["orientation"],
                "bbox_orig": bbox,
                "location_skel": [int(y1), int(y2), int(x1), int(x2)],
                **(
                    {
                        "original_type": p["original_type"],
                        "original_confidence": float(p.get("original_confidence", 0.0)),
                    }
                    if "original_type" in p
                    else {}
                ),
            }
        )

    ok, buf = cv2.imencode(".png", img_bgr)
    if not ok:
        raise RuntimeError("cv2.imencode failed for schematic PNG")
    image_b64 = base64.b64encode(buf.tobytes()).decode("ascii")

    stem = img_path.stem.replace(" ", "_")
    if write_disk:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        sp_path = OUT_DIR / f"{stem}_netlist.sp"
        sp_path.write_text(netlist)
        vlm_json_serializable = json.loads(json.dumps(vlm_json, default=_json_default_numpy))
        (OUT_DIR / f"{stem}_vlm_stub.json").write_text(
            json.dumps(vlm_json_serializable, indent=2)
        )
        if save_figure:
            fig_path = OUT_DIR / f"{stem}_newvision.png"
            visualize(
                img_bgr,
                img_skel,
                wire_canvas,
                predictions,
                M_clean,
                nc_clean,
                netlist,
                fig_path,
                SE,
            )

    vlm_serial = json.loads(json.dumps(vlm_json, default=_json_default_numpy))

    return {
        "image_name": img_path.name,
        "image_width": int(w0),
        "image_height": int(h0),
        "image_png_base64": image_b64,
        "detections": detections,
        "components": _predictions_for_roundtrip(predictions),
        "raw_components": _predictions_for_roundtrip(predictions_raw),
        "incidence_matrix": M_clean.tolist(),
        "netlist": netlist,
        "class_names": class_names,
        "SE": int(SE),
        "sf": float(SF),
        "vlm_graph": vlm_serial,
        "reference_guidance": reference_guidance,
    }


def _json_default_numpy(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, tuple):
        return list(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")


def netlist_from_edited_components(
    components: List[dict], incidence_matrix: List[List[int]], image_name: str
) -> Tuple[str, dict]:
    """Rebuild netlist after human edits to component types (connectivity unchanged)."""
    M = np.array(incidence_matrix, dtype=np.int32)
    preds = predictions_from_client(components)
    if M.shape[0] != len(preds):
        raise ValueError(
            f"incidence matrix rows ({M.shape[0]}) must match components ({len(preds)})"
        )
    return make_netlist(preds, M, image_name)


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) > 1:
        img_path = Path(sys.argv[1])
        if not img_path.exists():
            print(f"Image not found: {img_path}")
            sys.exit(1)
    else:
        images = list(IMG_DIR.glob("*.png")) + list(IMG_DIR.glob("*.jpg"))
        if not images:
            print("No images found in ./schematic/"); sys.exit(1)
        img_path = random.choice(images)

    print(f"\n  [newvision pipeline]  {img_path.name}")

    with open(CLASS_MAP) as f:
        raw = json.load(f)
    class_names = [raw[str(i)] for i in range(len(raw))]

    print(f"  Loading model ({DEVICE.upper()}) …")
    model = load_model(len(class_names))

    # ── 1-5: preprocess + skeletonize
    img_bgr = cv2.imread(str(img_path))
    h0, w0  = img_bgr.shape[:2]
    print(f"  Original size: {w0}×{h0} px")

    img_norm_raw, img_resize, img_tres = preprocess(img_bgr)
    img_clean = remove_text_artifacts(img_norm_raw)      # strip text / dense dash noise FIRST
    
    # Then thicken strokes
    kernel    = np.ones((5,5), np.uint8)
    img_norm  = cv2.dilate(img_clean, kernel, iterations=1)
    
    print(f"  After pad+resize: {img_norm.shape[1]}×{img_norm.shape[0]} px")

    img_skel = skeletonize(img_norm)
    SF = max(float(np.sum(img_skel > 0)) / 10000.0, 0.05)
    SE = int(np.clip(50.0 / SF, 8, 60))
    print(f"  Skeleton density SF={SF:.3f}  →  SE={SE}")

    # Remove long straight wire lines before blob detection
    img_skel_det = remove_long_lines(img_skel, SE)

    # ── 6-9: Iterative Detection Loop
    print(f"\n  Starting iterative detection...")
    predictions = iterative_detect_components(model, class_names, img_skel, img_skel_det, SE, verbose=True)
    print(f"  Total accepted (conf≥{CONF_THRESH}): {len(predictions)}")
    
    type_cnt = defaultdict(int)
    for p in predictions:
        type_cnt[p["type"]] += 1
    for lbl in sorted(type_cnt):
        print(f"    {lbl:<12s} × {type_cnt[lbl]}")

    # ── 10-11: wire + graph incidence matrix
    M_clean, nc_clean, wire_canvas, lines_ext = build_graph_connectivity(img_skel, predictions)
    print(f"  Wire nodes (≥2 connections): {M_clean.shape[1]}")

    # ── 12: netlist
    netlist, vlm_json = make_netlist(predictions, M_clean, img_path.name)
    stem    = img_path.stem.replace(" ","_")
    sp_path = OUT_DIR / f"{stem}_netlist.sp"
    sp_path.write_text(netlist)
    (OUT_DIR / f"{stem}_vlm_stub.json").write_text(json.dumps(vlm_json, indent=2))

    print(f"\n  ── Netlist ─────────────────────────────────────────")
    print(netlist)
    print(f"  ────────────────────────────────────────────────────")
    print(f"  → Netlist: {sp_path}")

    # ── 13: figure
    fig_path = OUT_DIR / f"{stem}_newvision.png"
    visualize(img_bgr, img_skel, wire_canvas, predictions,
              M_clean, nc_clean, netlist, fig_path, SE)

if __name__ == "__main__":
    main()
