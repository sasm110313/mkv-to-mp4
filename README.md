# 🎬 Python Video Converter (MKV to MP4)

A lightweight, fast, and user-friendly GUI tool to convert video files (MKV, AVI, MOV, etc.) to **MP4**. Built with Python and Tkinter, powered by **FFmpeg**.

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![FFmpeg](https://img.shields.io/badge/Dependency-FFmpeg-green.svg)
![License](https://img.shields.io/badge/License-MIT-orange.svg)

## ✨ Features

*   **Smart Conversion:**
    1.  First, it attempts a **Codec Copy** (remuxing). This is extremely fast and preserves original quality (changes container from MKV to MP4 without re-encoding).
    2.  If copy fails (e.g., incompatible audio), it automatically falls back to **Ultrafast Re-encoding** (`libx264`).
*   **Real-time Progress Bar:** Calculates completion percentage based on video duration.
*   **Audio Handling:** Automatically converts audio to AAC if necessary for MP4 compatibility.
*   **Live Logging:** View ffmpeg output and status updates directly in the GUI.
*   **Non-Blocking UI:** Runs conversion in a separate thread so the application doesn't freeze.

---

## ⚠️ Prerequisites (Important)

This tool relies on **FFmpeg** and **FFprobe** to process video files. You **must** have them installed and added to your system Path.

### 📦 Installing FFmpeg via Chocolatey (Recommended for Windows)

The easiest way to install FFmpeg on Windows is using [Chocolatey](https://chocolatey.org/). Open PowerShell as Administrator and run:

```powershell
choco install ffmpeg
```

> **Note:** After installation, restart your terminal or computer to ensure `ffmpeg` and `ffprobe` are recognized.

### Manual Installation
If you don't use Chocolatey, download the binaries from the [official FFmpeg website](https://ffmpeg.org/download.html) and add the `bin` folder to your Windows System Environment Variables (PATH).

---

## 🚀 How to Run

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
    cd YOUR_REPO_NAME
    ```

2.  **Run the script:**
    No external Python libraries (`pip install`) are required. The script uses standard libraries (`tkinter`, `subprocess`, `threading`).

    ```bash
    python main.py
    ```

3.  **Usage:**
    *   Click **"Browse File"** (انتخاب فایل) to select your video.
    *   Click **"Start Conversion"** (شروع تبدیل).
    *   Wait for the progress bar to reach 100%.

---

## 🛠️ How it Works

The script follows this logic:

1.  **Get Duration:** Uses `ffprobe` to determine the total length of the video.
2.  **Try Remux (Fast):** Executes `ffmpeg -i input -c copy ...`. If the return code is `0`, it's done.
3.  **Fallback (Safe):** If the first step fails, it executes `ffmpeg -i input -c:v libx264 -preset ultrafast ...` to re-encode the video while keeping it fast.

---

## 📝 License

This project is open-source and available under the [MIT License](LICENSE).

---
*Created with ❤️ using Python.*
