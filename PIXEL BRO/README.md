# ❖ Pixel Bro - Master Suite v1.0

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Internship](https://img.shields.io/badge/Internship-Pripsh--IT--Solution-00d2ff)
![Framework](https://img.shields.io/badge/Framework-CustomTkinter-orange)

**Pixel Bro** is a high-performance, multi-threaded batch image processing application. Developed as a task for the **Pripsh IT Solution Internship**, this tool allows users to apply professional filters, branding watermarks, and resolution scaling to large batches of images simultaneously without UI lag.

---

## 🚀 Key Features

### 1. Multi-Threaded Engage Engine
The application uses a dedicated background thread for image processing. This ensures the UI remains 100% responsive even while the engine is processing hundreds of high-resolution assets in the background.

### 2. Pro HUD (Heads-Up Display)
* **Render Estimate:** Real-time calculation of predicted file size before exporting.
* **Reduction Logic:** Shows the percentage of storage space saved through optimization.
* **Integrity Meter:** Monitors quality and resolution integrity during scaling.

### 3. Identity & Branding Vault
* **9-Point Grid:** Precise positioning system for watermarks (Top-Left to Bottom-Right).
* **Memory Vault:** Saves specific settings for each image individually or applies them as a batch.
* **Dynamic Scaling:** Watermarks scale proportionally (1% - 50%) to the image height for high-res clarity.

### 4. Visual Intensity Engine
* **RGB Channel Control:** Fine-tune Red, Green, and Blue intensities individually.
* **Global Filters:** Real-time Brightness and Contrast balancing.
* **Social Presets:** One-click resizing for Instagram, YouTube, and Facebook.

---

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/EKANSH-GAUTAM/PRIPSH-INTERNSHIP.git](https://github.com/EKANSH-GAUTAM/PRIPSH-INTERNSHIP.git)

2. **INSTALL DEPENDENCIES:**
   pip install customtkinter Pillow

3. **Run the application:**
   python PixelBro.py

4. **EXECUTABLE FILE:**
  To bundle Pixel Bro into a standalone Windows executable for users without Python:
  **pyinstaller --noconsole --onefile --collect-all customtkinter --name "PixelBro_v1" PIXELBRO.py**