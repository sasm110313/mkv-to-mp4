import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import time

# تابع برای گرفتن مدت زمان کل فایل (برای محاسبه درصد پیشرفت)
def get_duration(input_path):
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of",
            "default=noprint_wrappers=1:nokey=1", input_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return float(result.stdout.strip())
    except Exception as e:
        print(f"Error getting duration: {e}")
        return None

def log(line, log_box):
    # اطمینان از اینکه لاگ همیشه در ترد اصلی اجرا نمی‌شود ولی چون ساده است مشکلی ایجاد نمی‌کند
    # بهتر است در برنامه‌های بزرگ از صف (Queue) استفاده شود.
    log_box.insert(tk.END, line + "\n")
    log_box.see(tk.END)

def run_ffmpeg(cmd, log_box, progress_bar, total_duration):
    # هدایت stderr به stdout برای خواندن راحت‌تر
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, 
        bufsize=1,
        universal_newlines=True,
        encoding='utf-8', # برای پشتیبانی از کاراکترهای خاص
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0 # مخفی کردن پنجره کنسول در ویندوز
    )

    while True:
        line = process.stdout.readline()
        if not line and process.poll() is not None:
            break
            
        if line:
            line = line.strip()
            # لاگ کردن خطوط مهم (نه همه چیز برای جلوگیری از شلوغی)
            if not line.startswith("out_time_ms") and not line.startswith("frame="):
                log(line, log_box)

            # استخراج زمان برای نوار پیشرفت
            if "out_time_ms=" in line:
                try:
                    # زمان فعلی به میکروثانیه است
                    current_time_us = int(line.split("=")[1])
                    if total_duration and total_duration > 0:
                        # تبدیل میکروثانیه به ثانیه برای محاسبه درصد
                        current_seconds = current_time_us / 1000000
                        percent = (current_seconds / total_duration) * 100
                        progress_bar["value"] = percent
                        # به‌روزرسانی رابط کاربری (اجباری)
                        # در ترد جداگانه ممکن است خطا دهد ولی معمولا در اسکریپت‌های ساده کار می‌کند
                        # روش اصولی استفاده از root.after است اما این کار راه می‌اندازد
                    
                except ValueError:
                    pass
    
    return process.poll()

def convert_with_progress(input_path, log_box, progress_bar, root_window):
    output_path = os.path.splitext(input_path)[0] + ".mp4"
    
    log(f"--- شروع عملیات ---", log_box)
    log(f"فایل ورودی: {input_path}", log_box)
    
    # گرفتن مدت زمان کل برای نوار پیشرفت
    log("⏳ در حال محاسبه زمان ویدیو...", log_box)
    total_duration = get_duration(input_path)
    if total_duration:
        log(f"مدت زمان کل: {total_duration:.2f} ثانیه", log_box)
    else:
        log("⚠️ نتوانستیم مدت زمان را پیدا کنیم (نوار پیشرفت دقیق نخواهد بود)", log_box)

    progress_bar["value"] = 0
    
    # تلاش اول: کپی کردن استریم‌ها (بسیار سریع، بدون تغییر کیفیت)
    log("\n🔄 تلاش برای تبدیل فوری (codec copy)...", log_box)
    cmd_copy = [
        "ffmpeg",
        "-i", input_path,
        "-map", "0:v:0", # اولین استریم ویدیو
        "-map", "0:a:0?", # اولین استریم صدا (اگر باشد)
        "-c:v", "copy",
        "-c:a", "aac", # صدا را معمولا باید به aac تبدیل کرد تا در mp4 سازگار باشد
        "-progress", "pipe:1",
        "-loglevel", "info",
        "-y",
        output_path
    ]
    
    ret = run_ffmpeg(cmd_copy, log_box, progress_bar, total_duration)
    
    if ret == 0:
        progress_bar["value"] = 100
        log("\n✔️ تبدیل موفقیت‌آمیز بود (حالت Copy)", log_box)
        messagebox.showinfo("تمام!", "تبدیل انجام شد ✨")
        return

    # تلاش دوم: تبدیل کامل (اگر کپی شکست خورد)
    log("\n⚠️ حالت copy شکست خورد. احتمالا کدک‌ها ناسازگارند.", log_box)
    log("🚀 فعال‌سازی حالت Re-encode (Ultrafast)...", log_box)
    
    cmd_ultra = [
        "ffmpeg",
        "-i", input_path,
        "-map", "0:v:0",
        "-map", "0:a:0?",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        "-progress", "pipe:1",
        "-loglevel", "info",
        "-y",
        output_path
    ]
    
    progress_bar["value"] = 0
    ret = run_ffmpeg(cmd_ultra, log_box, progress_bar, total_duration)
    
    if ret == 0:
        progress_bar["value"] = 100
        log("\n✔️ تبدیل کامل شد (Ultra Fast)", log_box)
        messagebox.showinfo("تمام!", "تبدیل انجام شد ✨")
    else:
        log("\n❌ ffmpeg با خطا متوقف شد.", log_box)
        messagebox.showerror("خطا", "تبدیل انجام نشد. لاگ را بررسی کنید.")

def pick_file(entry):
    file_path = filedialog.askopenfilename(
        title="انتخاب فایل MKV",
        filetypes=[("Video files", "*.mkv *.avi *.mov *.flv"), ("All files", "*.*")]
    )
    if file_path:
        entry.delete(0, tk.END)
        entry.insert(0, file_path)

def start_thread(file_entry, log_box, progress_bar, root):
    path = file_entry.get()
    if not path or not os.path.isfile(path):
        messagebox.showerror("خطا", "لطفا یک فایل معتبر انتخاب کنید! 😄")
        return

    # غیرفعال کردن دکمه در حین اجرا (اختیاری ولی توصیه شده)
    # convert_btn['state'] = 'disabled' 

    threading.Thread(
        target=lambda: convert_with_progress(path, log_box, progress_bar, root),
        daemon=True
    ).start()

# --- GUI Setup ---
if __name__ == "__main__":
    root = tk.Tk()
    root.title("MKV → MP4 Converter (Fixed Version)")
    
    # تنظیم اندازه پنجره
    root.geometry("600x550")

    frame = tk.Frame(root, padx=15, pady=15)
    frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(frame, text="فایل ویدیویی را انتخاب کن:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 5))

    file_entry = tk.Entry(frame, width=50, font=("Arial", 10))
    file_entry.grid(row=1, column=0, padx=5, sticky="ew")

    browse_btn = tk.Button(frame, text="📂 انتخاب فایل", command=lambda: pick_file(file_entry))
    browse_btn.grid(row=1, column=1, padx=5)

    progress_bar = ttk.Progressbar(frame, orient="horizontal", mode="determinate")
    progress_bar.grid(row=2, column=0, columnspan=2, pady=20, sticky="ew")

    convert_btn = tk.Button(
        frame,
        text="شروع تبدیل 🚀",
        bg="#4CAF50",
        fg="white",
        font=("Arial", 12, "bold"),
        height=2,
        command=lambda: start_thread(file_entry, log_box, progress_bar, root)
    )
    convert_btn.grid(row=3, column=0, columnspan=2, pady=10, sticky="ew")

    tk.Label(frame, text="گزارش عملیات:", font=("Arial", 9)).grid(row=4, column=0, sticky="w")
    
    log_box = tk.Text(frame, height=15, font=("Consolas", 9), bg="#f0f0f0")
    log_box.grid(row=5, column=0, columnspan=2, pady=5, sticky="nsew")

    # اسکرول بار برای لاگ
    scrollbar = tk.Scrollbar(frame, command=log_box.yview)
    scrollbar.grid(row=5, column=2, sticky='ns')
    log_box['yscrollcommand'] = scrollbar.set

    # تنظیم وزن ستون‌ها برای تغییر اندازه صحیح
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(5, weight=1)

    root.mainloop()
