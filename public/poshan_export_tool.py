import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import time
import re
import hashlib
import json
from datetime import datetime
import pandas as pd
import threading

try:
    from PIL import Image, ImageOps, ImageFilter
    import pytesseract
except ImportError:
    print("Please install Pillow and pytesseract: pip install Pillow pytesseract")

try:
    import google.generativeai as genai
except ImportError:
    print("Please install google-generativeai: pip install google-generativeai")

# --- Configuration ---
# You may need to set the tesseract path if it's not in your system PATH
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class PoshanExportTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Poshan Export Tool")
        self.root.geometry("500x850")
        self.root.resizable(False, False)

        self.is_processing = False
        self.data_records = []
        self.temp_dir = "temp_screenshots"
        self.config_file = "config.json"
        
        # Default coordinates
        self.coord_x = tk.StringVar(value="500")
        self.coord_y1 = tk.StringVar(value="400")
        self.coord_y2 = tk.StringVar(value="700")
        self.coord_y3 = tk.StringVar(value="1000")
        self.ocr_lang = tk.StringVar(value="eng+hin")
        self.anchor_y1 = tk.StringVar(value="300")
        self.anchor_y2 = tk.StringVar(value="1800")
        self.max_retries = tk.StringVar(value="3")
        self.retry_delay = tk.StringVar(value="2")
        
        # OCR Preprocessing Defaults
        self.ocr_contrast = tk.StringVar(value="2.5")
        self.ocr_sharpness = tk.StringVar(value="2.0")
        self.ocr_brightness = tk.StringVar(value="1.2")
        self.ocr_threshold = tk.StringVar(value="140")
        self.ocr_denoise = tk.BooleanVar(value=True)

        # Gemini AI Integration
        self.gemini_api_key = tk.StringVar(value="")
        self.use_gemini = tk.BooleanVar(value=False)

        self.load_config()

        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir)

        self.setup_ui()

    def load_config(self):
        """Load coordinates and language from config file if it exists."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.coord_x.set(config.get("x", "500"))
                    self.coord_y1.set(config.get("y1", "400"))
                    self.coord_y2.set(config.get("y2", "700"))
                    self.coord_y3.set(config.get("y3", "1000"))
                    self.ocr_lang.set(config.get("lang", "eng+hin"))
                    self.anchor_y1.set(config.get("anchor_y1", "300"))
                    self.anchor_y2.set(config.get("anchor_y2", "1800"))
                    self.max_retries.set(config.get("max_retries", "3"))
                    self.retry_delay.set(config.get("retry_delay", "2"))
                    self.ocr_contrast.set(config.get("ocr_contrast", "2.5"))
                    self.ocr_sharpness.set(config.get("ocr_sharpness", "2.0"))
                    self.ocr_brightness.set(config.get("ocr_brightness", "1.2"))
                    self.ocr_threshold.set(config.get("ocr_threshold", "140"))
                    self.ocr_denoise.set(config.get("ocr_denoise", True))
                    self.gemini_api_key.set(config.get("gemini_api_key", ""))
                    self.use_gemini.set(config.get("use_gemini", False))
            except Exception as e:
                print(f"Error loading config: {e}")

    def save_config(self):
        """Save current coordinates and language to config file."""
        config = {
            "x": self.coord_x.get(),
            "y1": self.coord_y1.get(),
            "y2": self.coord_y2.get(),
            "y3": self.coord_y3.get(),
            "lang": self.ocr_lang.get(),
            "anchor_y1": self.anchor_y1.get(),
            "anchor_y2": self.anchor_y2.get(),
            "max_retries": self.max_retries.get(),
            "retry_delay": self.retry_delay.get(),
            "ocr_contrast": self.ocr_contrast.get(),
            "ocr_sharpness": self.ocr_sharpness.get(),
            "ocr_brightness": self.ocr_brightness.get(),
            "ocr_threshold": self.ocr_threshold.get(),
            "ocr_denoise": self.ocr_denoise.get(),
            "gemini_api_key": self.gemini_api_key.get(),
            "use_gemini": self.use_gemini.get()
        }
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
            self.log("Settings saved successfully.")
            messagebox.showinfo("Success", "Settings saved successfully.")
        except Exception as e:
            self.log(f"Save Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to save settings: {e}")

    def setup_ui(self):
        # Main Container with Scrollbar
        self.main_canvas = tk.Canvas(self.root)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.main_canvas.yview)
        self.scrollable_frame = ttk.Frame(self.main_canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.main_canvas.configure(
                scrollregion=self.main_canvas.bbox("all")
            )
        )

        self.main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.main_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.main_canvas.pack(side="left", fill="both", expand=True)

        main_frame = ttk.Frame(self.scrollable_frame, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="Poshan Export Tool", font=("Helvetica", 18, "bold"))
        title_label.pack(pady=(0, 10))

        # Status Section
        status_frame = ttk.LabelFrame(main_frame, text="Device Status", padding="10")
        status_frame.pack(fill=tk.X, pady=5)

        self.device_status_var = tk.StringVar(value="Status: Unknown")
        self.status_label = ttk.Label(status_frame, textvariable=self.device_status_var, font=("Helvetica", 10))
        self.status_label.pack(side=tk.LEFT)

        # Gemini AI Integration Section
        gemini_frame = ttk.LabelFrame(main_frame, text="Gemini AI Verification", padding="10")
        gemini_frame.pack(fill=tk.X, pady=5)

        ttk.Checkbutton(gemini_frame, text="Enable Gemini AI Correction", variable=self.use_gemini).pack(anchor=tk.W)
        
        key_frame = ttk.Frame(gemini_frame)
        key_frame.pack(fill=tk.X, pady=5)
        ttk.Label(key_frame, text="API Key:").pack(side=tk.LEFT)
        ttk.Entry(key_frame, textvariable=self.gemini_api_key, show="*", width=30).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # Settings Section
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.pack(fill=tk.X, pady=5)

        # OCR Language Selection
        lang_frame = ttk.Frame(settings_frame)
        lang_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(lang_frame, text="OCR Language:").pack(side=tk.LEFT, padx=(0, 10))
        lang_options = [("English", "eng"), ("Hindi", "hin"), ("English+Hindi", "eng+hin")]
        for text, val in lang_options:
            ttk.Radiobutton(lang_frame, text=text, variable=self.ocr_lang, value=val).pack(side=tk.LEFT, padx=5)

        # Coordinate Configuration
        coord_label = ttk.Label(settings_frame, text="Tap Coordinates (X, Y1, Y2, Y3):", font=("Helvetica", 9, "bold"))
        coord_label.pack(anchor=tk.W, pady=(0, 5))
        
        input_frame = ttk.Frame(settings_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(input_frame, text="X:").grid(row=0, column=0, padx=2)
        ttk.Entry(input_frame, textvariable=self.coord_x, width=6).grid(row=0, column=1, padx=5)
        
        ttk.Label(input_frame, text="Y1:").grid(row=0, column=2, padx=2)
        ttk.Entry(input_frame, textvariable=self.coord_y1, width=6).grid(row=0, column=3, padx=5)
        
        ttk.Label(input_frame, text="Y2:").grid(row=0, column=4, padx=2)
        ttk.Entry(input_frame, textvariable=self.coord_y2, width=6).grid(row=0, column=5, padx=5)
        
        ttk.Label(input_frame, text="Y3:").grid(row=0, column=6, padx=2)
        ttk.Entry(input_frame, textvariable=self.coord_y3, width=6).grid(row=0, column=7, padx=5)

        # Scroll Anchor Configuration
        anchor_label = ttk.Label(settings_frame, text="Scroll Anchor Region (Y Start - Y End):", font=("Helvetica", 9, "bold"))
        anchor_label.pack(anchor=tk.W, pady=(0, 5))

        anchor_frame = ttk.Frame(settings_frame)
        anchor_frame.pack(fill=tk.X)

        ttk.Label(anchor_frame, text="Y Start:").grid(row=0, column=0, padx=2)
        ttk.Entry(anchor_frame, textvariable=self.anchor_y1, width=8).grid(row=0, column=1, padx=5)

        ttk.Label(anchor_frame, text="Y End:").grid(row=0, column=2, padx=2)
        ttk.Entry(anchor_frame, textvariable=self.anchor_y2, width=8).grid(row=0, column=3, padx=5)

        # Retry Configuration
        retry_label = ttk.Label(settings_frame, text="Retry Settings (Max Retries, Delay sec):", font=("Helvetica", 9, "bold"))
        retry_label.pack(anchor=tk.W, pady=(10, 5))

        retry_frame = ttk.Frame(settings_frame)
        retry_frame.pack(fill=tk.X)

        ttk.Label(retry_frame, text="Max Retries:").grid(row=0, column=0, padx=2)
        ttk.Entry(retry_frame, textvariable=self.max_retries, width=8).grid(row=0, column=1, padx=5)

        ttk.Label(retry_frame, text="Delay (s):").grid(row=0, column=2, padx=2)
        ttk.Entry(retry_frame, textvariable=self.retry_delay, width=8).grid(row=0, column=3, padx=5)

        # OCR Preprocessing Section
        ocr_frame = ttk.LabelFrame(main_frame, text="OCR Preprocessing", padding="10")
        ocr_frame.pack(fill=tk.X, pady=5)

        ocr_input_frame = ttk.Frame(ocr_frame)
        ocr_input_frame.pack(fill=tk.X)

        ttk.Label(ocr_input_frame, text="Contrast:").grid(row=0, column=0, sticky=tk.W, padx=2)
        ttk.Entry(ocr_input_frame, textvariable=self.ocr_contrast, width=6).grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(ocr_input_frame, text="Sharpness:").grid(row=0, column=2, sticky=tk.W, padx=2)
        ttk.Entry(ocr_input_frame, textvariable=self.ocr_sharpness, width=6).grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(ocr_input_frame, text="Brightness:").grid(row=1, column=0, sticky=tk.W, padx=2)
        ttk.Entry(ocr_input_frame, textvariable=self.ocr_brightness, width=6).grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(ocr_input_frame, text="Threshold:").grid(row=1, column=2, sticky=tk.W, padx=2)
        ttk.Entry(ocr_input_frame, textvariable=self.ocr_threshold, width=6).grid(row=1, column=3, padx=5, pady=2)

        ttk.Checkbutton(ocr_frame, text="Enable Denoising", variable=self.ocr_denoise).pack(anchor=tk.W, pady=5)

        self.save_btn = ttk.Button(settings_frame, text="Save Settings", command=self.save_config)
        self.save_btn.pack(pady=(10, 0))

        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)

        self.check_btn = ttk.Button(btn_frame, text="Check Device", command=self.check_device)
        self.check_btn.pack(side=tk.LEFT, padx=5)

        self.start_btn = ttk.Button(btn_frame, text="Start Export", command=self.start_export_thread)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        # Loading Spinner (Progressbar)
        self.progress = ttk.Progressbar(btn_frame, mode='indeterminate', length=100)

        # Progress/Log Section
        log_frame = ttk.LabelFrame(main_frame, text="Activity Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = tk.Text(log_frame, height=8, state=tk.DISABLED, font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def run_adb(self, command):
        retries = 0
        try:
            max_retries = int(self.max_retries.get())
            delay = int(self.retry_delay.get())
        except ValueError:
            max_retries = 3
            delay = 2

        while retries <= max_retries:
            try:
                result = subprocess.run(["adb"] + command.split(), capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    return result.stdout.strip()
                else:
                    self.log(f"ADB Command Failed (Attempt {retries+1}/{max_retries+1}): {result.stderr.strip()}")
            except Exception as e:
                self.log(f"ADB Error (Attempt {retries+1}/{max_retries+1}): {str(e)}")
            
            retries += 1
            if retries <= max_retries:
                time.sleep(delay)
        
        return None

    def check_device(self):
        output = self.run_adb("devices")
        if output:
            lines = output.split('\n')
            devices = [line for line in lines[1:] if line.strip() and 'device' in line]
            if devices:
                self.device_status_var.set("Status: Connected")
                self.status_label.config(foreground="green")
                self.log(f"Device detected: {devices[0].split()[0]}")
                return True
            else:
                self.device_status_var.set("Status: Not Connected")
                self.status_label.config(foreground="red")
                self.log("No device found. Ensure USB debugging is enabled.")
                return False
        return False

    def capture_screenshot(self, filename="screen.png"):
        filepath = os.path.join(self.temp_dir, filename)
        self.run_adb(f"shell screencap -p /sdcard/{filename}")
        self.run_adb(f"pull /sdcard/{filename} {filepath}")
        self.run_adb(f"shell rm /sdcard/{filename}")
        return filepath

    def tap_screen(self, x, y):
        self.run_adb(f"shell input tap {x} {y}")
        time.sleep(1)

    def perform_scroll(self):
        # Swipe up (scroll down)
        self.run_adb("shell input swipe 500 1500 500 500 500")
        time.sleep(2)

    def get_region_hash(self, image_path):
        """Get hash of a specific region to ignore status bars/clocks."""
        try:
            img = Image.open(image_path)
            width, height = img.size
            
            # Use user-defined anchor region
            try:
                y1 = int(self.anchor_y1.get())
                y2 = int(self.anchor_y2.get())
            except ValueError:
                y1, y2 = 300, 1800 # Default fallback
                
            # Ensure coordinates are within bounds
            y1 = max(0, min(y1, height - 1))
            y2 = max(y1 + 1, min(y2, height))
            
            # Crop to region (left, top, right, bottom)
            region = img.crop((0, y1, width, y2))
            
            # Convert to bytes and hash
            return hashlib.md5(region.tobytes()).hexdigest()
        except Exception as e:
            self.log(f"Hash Error: {str(e)}")
            # Fallback to full file hash
            with open(image_path, "rb") as f:
                return hashlib.md5(f.read()).hexdigest()

    def preprocess_image(self, image_path):
        """Pre-process image to improve OCR accuracy."""
        try:
            from PIL import ImageEnhance, ImageOps
            img = Image.open(image_path)
            
            # Get user parameters
            try:
                contrast_factor = float(self.ocr_contrast.get())
                sharpness_factor = float(self.ocr_sharpness.get())
                brightness_factor = float(self.ocr_brightness.get())
                threshold_val = int(self.ocr_threshold.get())
            except ValueError:
                contrast_factor, sharpness_factor, brightness_factor, threshold_val = 2.5, 2.0, 1.2, 140

            # 1. Convert to grayscale
            img = ImageOps.grayscale(img)
            
            # 2. Autocontrast (Normalize histogram)
            img = ImageOps.autocontrast(img)
            
            # 3. Upscale early - 3x is the sweet spot for Tesseract
            width, height = img.size
            img = img.resize((width * 3, height * 3), Image.Resampling.LANCZOS)
            
            # 4. Boost Brightness and Contrast
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(brightness_factor)
            
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(contrast_factor)
            
            # 5. Denoising (Optional/Configurable)
            if self.ocr_denoise.get():
                # Aggressive Median Filter for noise reduction
                img = img.filter(ImageFilter.MedianFilter(size=3))
                # Additional smoothing for aggressive noise reduction
                img = img.filter(ImageFilter.SMOOTH_MORE)
            
            # 6. Thresholding (Binarization)
            img = img.point(lambda x: 0 if x < threshold_val else 255, '1')
            
            # 7. Dilation (Thicken characters)
            # Using MinFilter on a black-on-white image expands the black areas (the text)
            img = img.filter(ImageFilter.MinFilter(size=3))
            
            # 8. Final Sharpening and Sharpness Enhancement
            img = img.convert('L')
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(sharpness_factor)
            
            # Save pre-processed image for OCR
            processed_path = image_path.replace(".png", "_processed.png")
            img.save(processed_path)
            return processed_path
        except Exception as e:
            self.log(f"Pre-processing Error: {str(e)}")
            return image_path

    def extract_text(self, image_path):
        retries = 0
        try:
            max_retries = int(self.max_retries.get())
            delay = int(self.retry_delay.get())
        except ValueError:
            max_retries = 3
            delay = 2

        while retries <= max_retries:
            try:
                # Pre-process image first
                processed_path = self.preprocess_image(image_path)
                
                # Tesseract configuration:
                # --psm 6: Assume a single uniform block of text.
                # --oem 3: Default engine mode (LSTM based).
                # -c load_system_dawg=0: Disable system dictionary (prevents "correcting" names to common words)
                # -c load_freq_dawg=0: Disable frequency dictionary
                # -c preserve_interword_spaces=1: Helps maintain layout for parsing
                custom_config = r'--oem 3 --psm 6 -c load_system_dawg=0 -c load_freq_dawg=0 -c preserve_interword_spaces=1'
                
                # Using selected language
                text = pytesseract.image_to_string(Image.open(processed_path), lang=self.ocr_lang.get(), config=custom_config)
                
                # Cleanup processed image
                if processed_path != image_path and os.path.exists(processed_path):
                    os.remove(processed_path)
                    
                if text.strip():
                    return text
                else:
                    self.log(f"OCR returned empty text (Attempt {retries+1}/{max_retries+1})")
            except Exception as e:
                self.log(f"OCR Error (Attempt {retries+1}/{max_retries+1}): {str(e)}")
            
            retries += 1
            if retries <= max_retries:
                time.sleep(delay)
                
        return ""

    def verify_with_gemini(self, record, raw_text):
        """Use Gemini AI to verify and correct Name and DOB from raw OCR text."""
        api_key = self.gemini_api_key.get().strip()
        if not self.use_gemini.get() or not api_key:
            return record

        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""
            You are an expert at correcting OCR errors from Indian health app screenshots.
            Raw OCR Text: {raw_text}
            
            Current Extracted Data:
            Name: {record['Name']}
            DOB: {record['DOB']}
            
            Please verify and correct the Name and Date of Birth (DOB) based on the raw text.
            - The Name is usually a person's name in English or Hindi.
            - The DOB should be in DD/MM/YYYY format.
            - If you see a name in Hindi, provide the English transliteration if possible, or keep it as is.
            - Return ONLY a JSON object with keys "Name" and "DOB". No other text.
            """
            
            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean JSON response if model adds markdown blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
                
            corrected_data = json.loads(response_text)
            
            if "Name" in corrected_data:
                record["Name"] = corrected_data["Name"]
            if "DOB" in corrected_data:
                record["DOB"] = corrected_data["DOB"]
                
            self.log(f"Gemini Correction Applied: {record['Name']} | {record['DOB']}")
            
        except Exception as e:
            self.log(f"Gemini AI Error: {str(e)}")
            
        return record

    def parse_data(self, text):
        # Basic cleaning: replace newlines with double spaces to preserve some separation
        raw_text = text
        text = text.replace('\n', '  ')
        
        # Regex patterns
        # Flexible date pattern supporting both / and - separators
        dob_pattern = r'(\d{2}[/-]\d{2}[/-]\d{4})'
        # Expanded gender pattern including Hindi and common variations
        gender_pattern = r'(Male|Female|पुरुष|महिला|Boy|Girl|बालक|बालिका)'
        
        dob_match = re.search(dob_pattern, text)
        gender_match = re.search(gender_pattern, text, re.IGNORECASE)
        
        record = {
            "Name": "Unknown",
            "Mother": "Unknown",
            "DOB": dob_match.group(1).replace('-', '/') if dob_match else "N/A",
            "Gender": gender_match.group(1) if gender_match else "N/A",
            "Mobile": "N/A",
            "Height": "N/A",
            "Weight": "N/A"
        }
        
        # Extract Mobile Number (10 digits, possibly starting with +91 or 0)
        mobile_pattern = r'(?:(?:\+|0{0,2})91[\s-]?)?([6-9]\d{9})'
        mobile_match = re.search(mobile_pattern, text)
        if mobile_match:
            record["Mobile"] = mobile_match.group(1)

        # Extract numbers for height/weight
        # Supports both English (cm/kg) and Hindi (सेमी/किग्रा) units
        height_match = re.search(r'(\d+\.?\d*)\s*(?:cm|सेमी)', text, re.IGNORECASE)
        weight_match = re.search(r'(\d+\.?\d*)\s*(?:kg|किग्रा)', text, re.IGNORECASE)
        
        if height_match: record["Height"] = height_match.group(1)
        if weight_match: record["Weight"] = weight_match.group(1)
        
        # Heuristics for Name and Mother's Name
        name_labels = ['Name', 'Child Name', 'Beneficiary Name', 'नाम', 'बच्चे का नाम', 'लाभार्थी का नाम']
        mother_labels = ["Mother's Name", 'Mother Name', 'माता का नाम', 'माँ का नाम']
        
        # Try to find Name
        for label in name_labels:
            pattern = rf'{label}[:\s]+([A-Za-z\u0900-\u097F\s\.]+?)(?:\s\s|$|DOB|Gender|Mobile|Mother)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name_val = match.group(1).strip()
                if name_val and len(name_val) > 2:
                    record["Name"] = name_val
                    break
                    
        # Try to find Mother's Name
        for label in mother_labels:
            pattern = rf'{label}[:\s]+([A-Za-z\u0900-\u097F\s\.]+?)(?:\s\s|$|Name|DOB|Gender|Mobile)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                mother_val = match.group(1).strip()
                if mother_val and len(mother_val) > 2:
                    record["Mother"] = mother_val
                    break
        
        # Apply Gemini AI Correction if enabled
        record = self.verify_with_gemini(record, raw_text)
        
        return record

    def start_export_thread(self):
        """Run the export process in a separate thread to keep UI responsive."""
        if self.is_processing: return
        thread = threading.Thread(target=self.start_export)
        thread.daemon = True
        thread.start()

    def start_export(self):
        if not self.check_device():
            messagebox.showerror("Error", "No Android device connected via ADB.")
            return

        self.is_processing = True
        self.start_btn.config(state=tk.DISABLED)
        self.check_btn.config(state=tk.DISABLED)
        self.progress.pack(side=tk.LEFT, padx=10)
        self.progress.start(10)
        self.data_records = []
        
        self.log("Starting export process...")
        
        try:
            last_hash = ""
            consecutive_duplicates = 0
            
            while len(self.data_records) < 200: # Safety limit
                current_screen = self.capture_screenshot("current_list.png")
                current_hash = self.get_region_hash(current_screen)
                
                if current_hash == last_hash:
                    consecutive_duplicates += 1
                    if consecutive_duplicates > 2:
                        self.log("End of list detected.")
                        break
                else:
                    consecutive_duplicates = 0
                
                last_hash = current_hash
                
                # Logic to iterate through items on screen
                try:
                    x = int(self.coord_x.get())
                    item_y_coords = [
                        int(self.coord_y1.get()),
                        int(self.coord_y2.get()),
                        int(self.coord_y3.get())
                    ]
                except ValueError:
                    self.log("Invalid coordinate values. Using defaults.")
                    x = 500
                    item_y_coords = [400, 700, 1000]
                
                for y in item_y_coords:
                    if not self.is_processing: break
                    self.log(f"Opening profile at ({x}, {y})...")
                    self.tap_screen(x, y) # Tap item
                    time.sleep(2)
                    
                    # Capture profile details
                    profile_screen = self.capture_screenshot("profile.png")
                    text = self.extract_text(profile_screen)
                    record = self.parse_data(text)
                    
                    if record["DOB"] != "N/A": # Basic validation
                        # Check for duplicates in our list
                        if not any(r['DOB'] == record['DOB'] and r['Name'] == record['Name'] for r in self.data_records):
                            self.data_records.append(record)
                            self.log(f"Extracted: {record['Name']} | {record['DOB']}")
                    
                    # Go back to list
                    self.run_adb("shell input keyevent 4") # Back button
                    time.sleep(1)
                
                if not self.is_processing: break
                self.perform_scroll()
                
            self.export_excel()
            
        except Exception as e:
            self.log(f"Critical Error: {str(e)}")
        finally:
            self.cleanup()
            self.progress.stop()
            self.progress.pack_forget()
            self.is_processing = False
            self.start_btn.config(state=tk.NORMAL)
            self.check_btn.config(state=tk.NORMAL)
            self.log("Process finished.")

    def export_excel(self):
        if not self.data_records:
            self.log("No data extracted to export.")
            return
            
        df = pd.DataFrame(self.data_records)
        timestamp = datetime.now().strftime("%d-%m-%Y_%H-%M")
        filename = f"poshan_{timestamp}.xlsx"
        
        try:
            df.to_excel(filename, index=False)
            self.log(f"Successfully exported to {filename}")
            messagebox.showinfo("Success", f"Data exported to {filename}")
        except Exception as e:
            self.log(f"Export Error: {str(e)}")

    def cleanup(self):
        self.log("Cleaning up temporary files...")
        if os.path.exists(self.temp_dir):
            for file in os.listdir(self.temp_dir):
                try:
                    os.remove(os.path.join(self.temp_dir, file))
                except:
                    pass
            try:
                os.rmdir(self.temp_dir)
            except:
                pass

if __name__ == "__main__":
    root = tk.Tk()
    app = PoshanExportTool(root)
    root.mainloop()
