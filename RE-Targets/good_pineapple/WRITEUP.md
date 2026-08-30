# Writeup — Good pineapple (198 pts)

- **Category**: Steganography / Video Analysis / Forensics
- **Target File**: `challenge_a0aded5e47f5d0b2.mkv`
- **Flag**: `kaspersky{g3t_h1dd3n_b4d_4ppl3d_676767}`

---

## 1. Challenge Overview & Triage

The challenge provides a video file and the following description:

> *"I was told this video contains some secret data, but all I can see is noise. Maybe I am focusing on the wrong plane. Keep your eyes open: some details do not stay around for long."*

Inspecting the file metadata with `ffprobe`:

```bash
ffprobe challenge_a0aded5e47f5d0b2.mkv
```
- **Resolution**: $480 \times 360$
- **Framerate**: 30.0 fps
- **Duration**: 219.07s (6,572 frames)
- **Format**: Lossless FFV1 (1-bit grayscale black & white random noise)

---

## 2. Deciphering the Clues

Two crucial clues point to the exact steganography mechanisms:
1. *"all I can see is noise. Maybe I am focusing on the wrong plane."*
   - In computer vision and optics, **focal plane** refers to 3D depth perception. Noise that forms 3D shapes when viewed with divergent or convergent vision is a **Single Image Random Dot Stereogram (SIRDS / Magic Eye)**.
2. *"some details do not stay around for long."*
   - Subliminal / transient single-frame flashes are injected into the video at specific timestamps.

---

## 3. Step 1 — Decoding the Autostereogram (SIRDS)

In an autostereogram, each horizontal scanline consists of pseudo-random noise repeated with a horizontal period $S(x, y) = S_0 + d(x, y)$, where $S_0$ is the background repeat period and $d(x,y)$ is the disparity shift representing depth.

### Measuring the Disparity
Analyzing horizontal correlation on any frame:
- The base repeating pattern period $S_0(t)$ smoothly shifts between **68 and 80 pixels**.
- 3D foreground objects have a disparity shift of **$\Delta S = \pm 12$ pixels**.

When comparing a pixel $I(x, y)$ with $I(x - S(x, y), y)$, identical values ($I(x) = I(x - S)$) indicate a pixel rendered at that depth.

### Python Solver (Decoding to 2D Video)

Using standard Python (`opencv-python` and `numpy`), we can decode the entire video into a clean 2D binary video:

```python
import cv2
import numpy as np

cap = cv2.VideoCapture('challenge_a0aded5e47f5d0b2.mkv')
w, h = int(cap.get(3)), int(cap.get(4))
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

out = cv2.VideoWriter(
    'good_pineapple_decoded.mp4',
    cv2.VideoWriter_fourcc(*'mp4v'),
    fps,
    (w, h),
    isColor=False
)

print(f"Decoding {total_frames} frames...")

for f in range(total_frames):
    ret, frame = cap.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    bin_f = (gray > 128).astype(np.uint8)
    
    # Estimate base period S0 for current frame
    corrs = [np.mean(bin_f[:, :-s] == bin_f[:, s:]) for s in range(65, 85)]
    S0 = 65 + int(np.argmax(corrs))
    
    # Foreground disparity shift: delta = 12
    S_fg = S0 - 12
    fg_mask = np.zeros_like(bin_f, dtype=np.float32)
    if 0 < S_fg < w:
        match = (bin_f[:, :-S_fg] == bin_f[:, S_fg:]).astype(np.float32)
        fg_mask[:, S_fg:] = match
        
    # Spatial blur to filter high frequency dot noise
    blurred = cv2.boxFilter(fg_mask, -1, (13, 13))
    clean_binary = ((blurred > 0.72) * 255).astype(np.uint8)
    
    out.write(clean_binary)

cap.release()
out.release()
print("Decoded video saved as good_pineapple_decoded.mp4")
```

Playing the decoded video reveals the iconic **Bad Apple** music video, with the opening apple replaced by a **Pineapple** (matching the challenge title *Good pineapple*).

---

## 4. Step 2 — Extracting Single-Frame Flash Steganography

Watching the decoded video carefully, one notices subtle, momentary flickers. Because these letters only appear for **exactly 1 frame (1/30th of a second)**, they cannot be read comfortably by human eyes during playback.

### Algorithmic 1-Frame Flash Detection
A 1-frame flash is active in frame $F$ but absent in both adjacent temporal neighbors $F-1$ and $F+1$:

$$\text{Flash}(x,y) = (F_t \neq F_{t-1}) \land (F_t \neq F_{t+1})$$

We can write a simple script to detect every frame with an isolated flash:

```python
import cv2
import numpy as np
from PIL import Image

cap = cv2.VideoCapture('good_pineapple_decoded.mp4')
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

frames = []
while True:
    ret, frame = cap.read()
    if not ret: break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frames.append((gray > 128).astype(np.uint8))
cap.release()

print("Scanning for 1-frame flashes...")
# Notice that characters appear at an exact cadence of ~145.35 frames (~4.84s)
# Starting at Frame 526: F_k = round(526 + k * 145.35)
flag_chars = []

for k in range(40):
    center_f = int(round(526 + k * 145.35))
    if center_f >= len(frames) - 1:
        break
    
    best_f, best_area, best_crop = None, 0, None
    for f in range(center_f - 10, center_f + 11):
        c, p, n = frames[f], frames[f-1], frames[f+1]
        flash = ((c != p) & (c != n)).astype(np.uint8)
        flash[:, :85] = 0  # Ignore left boundary artifacts
        
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(flash)
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            w, h = stats[i, cv2.CC_STAT_WIDTH], stats[i, cv2.CC_STAT_HEIGHT]
            x, y = stats[i, cv2.CC_STAT_LEFT], stats[i, cv2.CC_STAT_TOP]
            if area > best_area and 10 <= w <= 160 and 15 <= h <= 160:
                best_area = area
                best_f = f
                best_crop = (c[y:y+h, x:x+w] * 255).astype(np.uint8)
                
    if best_crop is not None:
        Image.fromarray(best_crop).save(f"slot_{k:02d}_f{best_f}.png")
        print(f"Slot {k:02d} @ Frame {best_f} ({best_f/fps:.2f}s)")
```

---

## 5. Step 3 — Font Identification & Character Disambiguation

Comparing the extracted glyphs against system fonts reveals the exact match is **`Ubuntu-Bold`**:
- **`g` vs `{`**: At `F01979` (Slot 10), the glyph has a closed upper bowl and curved descender hook, confirming the letter **`g`** (*"get"*).
- **`l` vs `1`**: At `F04593` (Slot 28), the glyph has a smooth curved tail at the bottom characteristic of Ubuntu-Bold's lowercase **`l`**, distinguishing it from `1` (which has a flat base).
- **`d`**: At `F04884` (Slot 30), the letter **`d`** appears, forming the meme phrase *"bad appled"*.

### Chronological Character Table:

| Slot | Frame | Timestamp | Glyph | Interpretation |
|:---:|:---:|:---:|:---:|:---|
| **00–08** | 526–1688 | 17.5s – 56.3s | `k` `a` `s` `p` `e` `r` `s` `k` `y` | Prefix: `kaspersky` |
| **09** | 1835 | 61.2s | `{` | Opening delimiter `{` |
| **10–13** | 1979–2414 | 66.0s – 80.5s | `g` `3` `t` `_` | `g3t_` ("get") |
| **14–20** | 2560–3429 | 85.3s – 114.3s | `h` `1` `d` `d` `3` `n` `_` | `h1dd3n_` ("hidden") |
| **21–24** | 3577–4019 | 119.2s – 134.0s | `b` `4` `d` `_` | `b4d_` ("bad") |
| **25–31** | 4158–5029 | 138.6s – 167.6s | `4` `p` `p` `l` `3` `d` `_` | `4ppl3d_` ("appled", with letter `l`) |
| **32–37** | 5174–5901 | 172.5s – 196.7s | `6` `7` `6` `7` `6` `7` | Suffix: `676767` |
| **38** | 6046 | 201.5s | `}` | Closing delimiter `}` |

Combining the parts:
$$\text{kaspersky} + \{ + \text{g3t\_} + \text{h1dd3n\_} + \text{b4d\_} + \text{4ppl3d\_} + \text{676767} + \}$$

---

## 6. Final Flag

```text
kaspersky{g3t_h1dd3n_b4d_4ppl3d_676767}
```
