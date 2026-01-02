import os
import fitz
import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
from tkinterdnd2 import DND_FILES, TkinterDnD
from datetime import datetime
import base64
import sys  
import configparser
import re
from collections import defaultdict
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed
import tempfile
import shutil
import tkinter as tk

# ============ MODERN COLOR SCHEME ============
COLORS = {
    'primary': '#6366F1',           # Indigo
    'primary_hover': '#4F46E5',     # Darker Indigo
    'secondary': '#0EA5E9',         # Sky Blue
    'secondary_hover': '#0284C7',   # Darker Sky Blue
    'success': '#10B981',           # Emerald
    'success_hover': '#059669',     # Darker Emerald
    'danger': '#EF4444',            # Red
    'danger_hover': '#DC2626',      # Darker Red
    'warning': '#F59E0B',           # Amber
    'purple': '#8B5CF6',            # Purple
    'purple_hover': '#7C3AED',      # Darker Purple
    'dark_bg': '#0F172A',           # Slate 900
    'dark_card': '#1E293B',         # Slate 800
    'dark_card_hover': '#334155',   # Slate 700
    'dark_input': '#0F172A',        # Slate 900
    'dark_border': '#475569',       # Slate 600
    'text_primary': '#F8FAFC',      # Slate 50
    'text_secondary': '#94A3B8',    # Slate 400
    'text_muted': '#64748B',        # Slate 500
    'header_bg': '#1E1B4B',         # Indigo 950
    'accent': '#22D3EE',            # Cyan
}

CONFIG_FILE = os.path.join(os.getenv("APPDATA"), "SamaKarbalaTool", "config.ini")
os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
ENCODED_USERNAME = b'c3Nsb3Jr'
ENCODED_PASSWORD = b'c3Nsb3JrNjM0ODI3QEAjI2FsaWhhc3Nhbg=='
USERNAME = base64.b64decode(ENCODED_USERNAME).decode('utf-8')
PASSWORD = base64.b64decode(ENCODED_PASSWORD).decode('utf-8')


def check_first_run():
    if not os.path.exists(CONFIG_FILE):
        return True
    config = configparser.ConfigParser()
    try:
        config.read(CONFIG_FILE)
        return not (config.has_section("Login") and config.get("Login", "used", fallback="false") == "true")
    except configparser.MissingSectionHeaderError:
        os.remove(CONFIG_FILE)
        return True

def save_login_state():
    config = configparser.ConfigParser()
    config["Login"] = {"used": "true"}
    with open(CONFIG_FILE, "w") as f:
        config.write(f)


def prompt_login():
    login_window = ctk.CTk()
    login_window.title("Central Poultry Lab - Authentication")
    login_window.geometry("480x620")
    login_window.resizable(False, False)
    login_window.configure(fg_color=COLORS['dark_bg'])
    
    # Center window
    login_window.update_idletasks()
    width = login_window.winfo_width()
    height = login_window.winfo_height()
    x = (login_window.winfo_screenwidth() // 2) - (width // 2)
    y = (login_window.winfo_screenheight() // 2) - (height // 2)
    login_window.geometry(f'{width}x{height}+{x}+{y}')

    login_status = ctk.StringVar()
    login_result = {"success": False}

    # Header with modern design
    header_frame = ctk.CTkFrame(login_window, fg_color=COLORS['header_bg'], corner_radius=0, height=150)
    header_frame.pack(fill="x", pady=0)
    header_frame.pack_propagate(False)
    
    # Icon circle
    icon_frame = ctk.CTkFrame(header_frame, fg_color=COLORS['primary'], corner_radius=40, width=80, height=80)
    icon_frame.pack(pady=(25, 10))
    icon_frame.pack_propagate(False)
    ctk.CTkLabel(icon_frame, text="", font=("Segoe UI Emoji", 36)).place(relx=0.5, rely=0.5, anchor="center")
    
    ctk.CTkLabel(header_frame, text="Central Poultry Lab", 
                 font=("Segoe UI", 22, "bold"), text_color=COLORS['text_primary']).pack()
    ctk.CTkLabel(header_frame, text="Sama Karbala Company", 
                 font=("Segoe UI", 11), text_color=COLORS['text_muted']).pack()

    # Login form card
    form_card = ctk.CTkFrame(login_window, fg_color=COLORS['dark_card'], corner_radius=20)
    form_card.pack(pady=25, padx=40, fill="both", expand=True)

    ctk.CTkLabel(form_card, text="Sign In", font=("Segoe UI", 20, "bold"), 
                 text_color=COLORS['text_primary']).pack(pady=(30, 5))
    ctk.CTkLabel(form_card, text="Enter your credentials to continue", 
                 font=("Segoe UI", 11), text_color=COLORS['text_muted']).pack(pady=(0, 25))

    ctk.CTkLabel(form_card, text="Username", font=("Segoe UI", 12, "bold"), 
                 text_color=COLORS['text_secondary'], anchor="w").pack(fill="x", padx=30, pady=(0, 5))
    user_entry = ctk.CTkEntry(form_card, height=50, placeholder_text="Enter username",
                               fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                               border_width=2, corner_radius=12, font=("Segoe UI", 12))
    user_entry.pack(fill="x", padx=30, pady=(0, 15))

    ctk.CTkLabel(form_card, text="Password", font=("Segoe UI", 12, "bold"), 
                 text_color=COLORS['text_secondary'], anchor="w").pack(fill="x", padx=30, pady=(0, 5))
    pass_entry = ctk.CTkEntry(form_card, height=50, show="", placeholder_text="Enter password",
                               fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                               border_width=2, corner_radius=12, font=("Segoe UI", 12))
    pass_entry.pack(fill="x", padx=30, pady=(0, 25))
    
    def try_login():
        if user_entry.get() == USERNAME and pass_entry.get() == PASSWORD:
            save_login_state()
            login_result["success"] = True
            login_window.destroy()
        else:
            login_status.set("Invalid credentials. Contact Ali Hassan\nEmail: alihas634827@gmail.com")
            pass_entry.delete(0, 'end')
            pass_entry.configure(border_color=COLORS['danger'])
    
    pass_entry.bind("<Return>", lambda e: try_login())

    ctk.CTkButton(form_card, text="Sign In", command=try_login, height=50, 
                  font=("Segoe UI", 14, "bold"), fg_color=COLORS['primary'], 
                  hover_color=COLORS['primary_hover'], corner_radius=12).pack(fill="x", padx=30, pady=(0, 15))
    
    status_label = ctk.CTkLabel(form_card, textvariable=login_status, text_color=COLORS['danger'], 
                                font=("Segoe UI", 10), wraplength=300)
    status_label.pack(pady=(0, 20))

    login_window.mainloop()
    return login_result["success"]


def start_app():
    if check_first_run():
        if not prompt_login():
            sys.exit(0)

def process_single_frame_worker(cert_path, frame_path, temp_dir):
    try:
        frame_pdf = fitz.open(frame_path)
        frame_page = frame_pdf[0]
        cert_pdf = fitz.open(cert_path)
        output_chunk = fitz.open()
        
        top_margin = 50
        bottom_margin = 20
        side_margin = 20
        
        for i in range(len(cert_pdf)):
            new_page = output_chunk.new_page(width=frame_page.rect.width, height=frame_page.rect.height)
            target_rect = fitz.Rect(
                side_margin,
                top_margin,
                frame_page.rect.width - side_margin,
                frame_page.rect.height - bottom_margin
            )
            new_page.show_pdf_page(target_rect, cert_pdf, i)
            new_page.show_pdf_page(frame_page.rect, frame_pdf, 0)
            
        temp_filename = f"{os.path.basename(cert_path)}_{os.getpid()}.pdf"
        temp_path = os.path.join(temp_dir, temp_filename)
        output_chunk.save(temp_path)
        output_chunk.close()
        cert_pdf.close()
        frame_pdf.close()
        return temp_path
    except Exception as e:
        print(f"Error processing {cert_path}: {e}")
        return None

def process_certificates(frame_path, certificate_folder, output_path, progress_callback=None):
    try:
        pdf_files = [f for f in os.listdir(certificate_folder) if f.endswith(".pdf")]
        total = len(pdf_files)
        if total == 0:
            return False

        temp_dir = tempfile.mkdtemp()
        tasks = []
        
        with ProcessPoolExecutor() as executor:
            for filename in pdf_files:
                cert_path = os.path.join(certificate_folder, filename)
                tasks.append(executor.submit(process_single_frame_worker, cert_path, frame_path, temp_dir))
            
            processed_files = []
            for idx, future in enumerate(tasks):
                result = future.result()
                if result:
                    processed_files.append(result)
                if progress_callback:
                    progress_callback((idx + 1) / total)

        output = fitz.open()
        for temp_file in processed_files:
            try:
                chunk = fitz.open(temp_file)
                output.insert_pdf(chunk)
                chunk.close()
            except Exception as e:
                print(f"Error merging chunk {temp_file}: {e}")
        
        output.save(output_path)
        output.close()
        shutil.rmtree(temp_dir)
        return True
    except Exception as e:
        print("❌ Error:", e)
        return False

def merge_sr_worker(sr_number, relevant_pages, certificate_folder, output_folder):
    disease_order = [
        "AIV H9", "ND LASOTA", "AIV H5", "INFLUENZA H5 INDIRECT", "IBD", "IBD VP2",
        "Infectious Bronchitis Indirect 2.0", "Avian Reovirus Indirect", "ILT","ILT Gb" , "ILT Gl" ,"AE", "FAV1",
        "MS","MG", "SYNOVIAE","GALLISEPTICUM", "AEV", "METAPNEUMOVIRUS",
        "CAsTV", "salmD","LLAB" , "Astrovirus"
    ]
    
    disease_buckets = {disease: [] for disease in disease_order}
    unmatched_pages = []
    files_to_pages = defaultdict(list)
    
    for fname, pidx in relevant_pages:
        files_to_pages[fname].append(pidx)
    
    temp_docs = []

    for filename, page_indices in files_to_pages.items():
        path = os.path.join(certificate_folder, filename)
        try:
            doc = fitz.open(path)
            temp_docs.append(doc)
            for i in page_indices:
                page = doc.load_page(i)
                text = page.get_text().lower().replace("-", " ").strip()
                
                found = False
                for disease in disease_order:
                    if disease.lower() in text:
                        tmp = fitz.open()
                        tmp.insert_pdf(doc, from_page=i, to_page=i)
                        disease_buckets[disease].append(tmp)
                        found = True
                        break
                if not found:
                    tmp = fitz.open()
                    tmp.insert_pdf(doc, from_page=i, to_page=i)
                    unmatched_pages.append(tmp)
        except Exception as e:
            print(f"❌ Failed reading {filename}: {e}")

    if sum(len(v) for v in disease_buckets.values()) == 0 and not unmatched_pages:
        for doc in temp_docs: doc.close()
        return False

    output = fitz.open()
    for disease in disease_order:
        for doc in disease_buckets[disease]:
            output.insert_pdf(doc)
            doc.close()
    for doc in unmatched_pages:
        output.insert_pdf(doc)
        doc.close()

    output_path = os.path.join(output_folder, f"{sr_number}.pdf")
    output.save(output_path)
    output.close()
    
    for doc in temp_docs: doc.close()
    return True

def scan_sr_file_worker(args):
    filename, certificate_folder = args
    path = os.path.join(certificate_folder, filename)
    sr_pattern = re.compile(r"\bS[\s\.:;-]*R[\s\.:;-]*(\d{3,10})\b", re.IGNORECASE)
    ser_pattern = re.compile(r"\bS[\s\.:;-]*E[\s\.:;-]*R[\s\.:;-]*(\d{3,10})\b", re.IGNORECASE)
    found = []
    try:
        doc = fitz.open(path)
        for i, page in enumerate(doc):
            text = page.get_text()
            sr_matches = sr_pattern.findall(text)
            for sr in sr_matches:
                found.append((f"SR-{sr}", filename, i))
            ser_matches = ser_pattern.findall(text)
            for ser in ser_matches:
                found.append((f"SER-{ser}", filename, i))
        doc.close()
    except Exception as e:
        print(f"❌ Error reading {filename}: {e}")
    return found

def extract_all_sr_numbers(certificate_folder):
    number_pages = defaultdict(list)
    pdf_files = [f for f in os.listdir(certificate_folder) if f.lower().endswith(".pdf")]
    
    with ProcessPoolExecutor() as executor:
        tasks = [(f, certificate_folder) for f in pdf_files]
        results = executor.map(scan_sr_file_worker, tasks)
        
        for res in results:
            for number, filename, i in res:
                number_pages[number].append((filename, i))

    return number_pages

def merge_multiple_pdfs(pdf_paths, output_path):
    """Merge multiple PDF files into one"""
    try:
        output = fitz.open()
        for pdf_path in pdf_paths:
            if os.path.exists(pdf_path):
                doc = fitz.open(pdf_path)
                output.insert_pdf(doc)
                doc.close()
        output.save(output_path)
        output.close()
        return True
    except Exception as e:
        print(f"Error merging PDFs: {e}")
        return False

if __name__ == "__main__":
    multiprocessing.freeze_support()
    start_app()
    
    # === Enhanced Professional UI ===
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    root = TkinterDnD.Tk()
    root.title("Certificate Management System - Central Poultry Lab")
    
    # Set minimum window size
    root.minsize(1100, 800)
    
    # Get screen dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # Calculate window size (90% of screen or fixed size, whichever is smaller)
    window_width = min(1200, int(screen_width * 0.9))
    window_height = min(900, int(screen_height * 0.9))
    
    # Calculate position to center window
    x = (screen_width // 2) - (window_width // 2)
    y = (screen_height // 2) - (window_height // 2)
    
    # Set geometry with calculated size and position
    root.geometry(f'{window_width}x{window_height}+{x}+{y}')
    
    root.configure(bg=COLORS['dark_bg'])

    # === Professional Header with Modern Design ===
    header = ctk.CTkFrame(root, fg_color=COLORS['header_bg'], height=90, corner_radius=0)
    header.pack(fill="x", padx=0, pady=0)
    header.pack_propagate(False)
    
    header_content = ctk.CTkFrame(header, fg_color="transparent")
    header_content.pack(fill="both", expand=True, padx=40, pady=15)
    
    # Left side - Logo and title
    title_frame = ctk.CTkFrame(header_content, fg_color="transparent")
    title_frame.pack(side="left", fill="y")
    
    logo_container = ctk.CTkFrame(title_frame, fg_color="transparent")
    logo_container.pack(side="left", padx=(0, 15))
    
    logo_bg = ctk.CTkFrame(logo_container, fg_color=COLORS['primary'], corner_radius=15, width=55, height=55)
    logo_bg.pack()
    logo_bg.pack_propagate(False)
    ctk.CTkLabel(logo_bg, text="🔬", font=("Segoe UI Emoji", 26)).place(relx=0.5, rely=0.5, anchor="center")
    
    text_frame = ctk.CTkFrame(title_frame, fg_color="transparent")
    text_frame.pack(side="left", fill="y", pady=5)
    
    ctk.CTkLabel(text_frame, text="Certificate Manager Pro", 
                 font=("Segoe UI", 26, "bold"), text_color=COLORS['text_primary']).pack(anchor="w")
    ctk.CTkLabel(text_frame, text="Central Poultry Lab  •  Sama Karbala Company", 
                 font=("Segoe UI", 11), text_color=COLORS['text_muted']).pack(anchor="w")

    # Right side - Status badge
    status_frame = ctk.CTkFrame(header_content, fg_color="transparent")
    status_frame.pack(side="right", fill="y", pady=15)
    
    status_badge = ctk.CTkFrame(status_frame, fg_color=COLORS['success'], corner_radius=20, height=36)
    status_badge.pack()
    ctk.CTkLabel(status_badge, text="  ● System Ready  ", font=("Segoe UI", 11, "bold"), 
                 text_color="white").pack(padx=15, pady=8)

    # === Main Content Area ===
    main_container = ctk.CTkFrame(root, fg_color=COLORS['dark_bg'])
    main_container.pack(fill="both", expand=True, padx=0, pady=0)

    app = ctk.CTkTabview(main_container, corner_radius=15, 
                        fg_color=COLORS['dark_card'],
                        segmented_button_fg_color=COLORS['dark_bg'],
                        segmented_button_selected_color=COLORS['primary'],
                        segmented_button_selected_hover_color=COLORS['primary_hover'],
                        segmented_button_unselected_color=COLORS['dark_card_hover'],
                        segmented_button_unselected_hover_color=COLORS['dark_border'])
    app.pack(fill="both", expand=True, padx=25, pady=(15, 20))
    app._segmented_button.configure(font=("Segoe UI", 13, "bold"))

    # ==== TAB 1: Add Frame ====
    tab1 = app.add("  📄 Add Frame  ")
    tab1.configure(fg_color=COLORS['dark_card'])
    
    # Scrollable content
    tab1_scroll = ctk.CTkScrollableFrame(tab1, fg_color="transparent")
    tab1_scroll.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Header
    header1 = ctk.CTkFrame(tab1_scroll, fg_color="transparent")
    header1.pack(fill="x", pady=(0, 15))
    ctk.CTkLabel(header1, text="Apply Frame Template to Certificates", 
                 font=("Segoe UI", 20, "bold"), text_color=COLORS['text_primary']).pack(anchor="w")
    ctk.CTkLabel(header1, text="Add decorative frames to your certificate PDFs in bulk", 
                 font=("Segoe UI", 11), text_color=COLORS['text_muted']).pack(anchor="w", pady=(3, 0))
    
    # Section 1: Frame PDF
    section1 = ctk.CTkFrame(tab1_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    section1.pack(fill="x", pady=(0, 12))
    
    s1_header = ctk.CTkFrame(section1, fg_color="transparent")
    s1_header.pack(fill="x", padx=20, pady=(15, 10))
    step1_badge = ctk.CTkFrame(s1_header, fg_color=COLORS['primary'], corner_radius=15, width=30, height=30)
    step1_badge.pack(side="left")
    step1_badge.pack_propagate(False)
    ctk.CTkLabel(step1_badge, text="1", font=("Segoe UI", 12, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")
    ctk.CTkLabel(s1_header, text="  Select Frame Template", font=("Segoe UI", 14, "bold"), 
                 text_color=COLORS['text_primary']).pack(side="left")
    
    frame_entry = ctk.StringVar()
    frame_container = ctk.CTkFrame(section1, fg_color="transparent")
    frame_container.pack(fill="x", padx=20, pady=(0, 15))
    
    frame_input = ctk.CTkEntry(frame_container, textvariable=frame_entry, height=48, 
                               placeholder_text="📁 Drag & drop frame PDF here or click Browse...",
                               fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                               border_width=2, corner_radius=10, font=("Segoe UI", 11))
    frame_input.pack(side="left", fill="x", expand=True, padx=(0, 10))
    frame_input.drop_target_register(DND_FILES)
    frame_input.dnd_bind("<<Drop>>", lambda e: frame_entry.set(root.tk.splitlist(e.data)[0]))
    
    ctk.CTkButton(frame_container, text="📂 Browse", height=48, width=130,
                  command=lambda: frame_entry.set(filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])),
                  fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
                  corner_radius=10, font=("Segoe UI", 12, "bold")).pack(side="right")
    
    # Section 2: Certificate Folder
    section2 = ctk.CTkFrame(tab1_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    section2.pack(fill="x", pady=(0, 12))
    
    s2_header = ctk.CTkFrame(section2, fg_color="transparent")
    s2_header.pack(fill="x", padx=20, pady=(15, 10))
    step2_badge = ctk.CTkFrame(s2_header, fg_color=COLORS['secondary'], corner_radius=15, width=30, height=30)
    step2_badge.pack(side="left")
    step2_badge.pack_propagate(False)
    ctk.CTkLabel(step2_badge, text="2", font=("Segoe UI", 12, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")
    ctk.CTkLabel(s2_header, text="  Select Certificates Folder", font=("Segoe UI", 14, "bold"), 
                 text_color=COLORS['text_primary']).pack(side="left")
    
    cert_entry = ctk.StringVar()
    cert_container = ctk.CTkFrame(section2, fg_color="transparent")
    cert_container.pack(fill="x", padx=20, pady=(0, 15))
    
    cert_input = ctk.CTkEntry(cert_container, textvariable=cert_entry, height=48,
                              placeholder_text="📁 Drag & drop certificates folder here or click Browse...",
                              fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                              border_width=2, corner_radius=10, font=("Segoe UI", 11))
    cert_input.pack(side="left", fill="x", expand=True, padx=(0, 10))
    cert_input.drop_target_register(DND_FILES)
    cert_input.dnd_bind("<<Drop>>", lambda e: cert_entry.set(root.tk.splitlist(e.data)[0]))
    
    ctk.CTkButton(cert_container, text="📂 Browse", height=48, width=130,
                  command=lambda: cert_entry.set(filedialog.askdirectory()),
                  fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
                  corner_radius=10, font=("Segoe UI", 12, "bold")).pack(side="right")
    
    # Section 3: Output Settings
    section3 = ctk.CTkFrame(tab1_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    section3.pack(fill="x", pady=(0, 12))
    
    s3_header = ctk.CTkFrame(section3, fg_color="transparent")
    s3_header.pack(fill="x", padx=20, pady=(15, 10))
    step3_badge = ctk.CTkFrame(s3_header, fg_color=COLORS['success'], corner_radius=15, width=30, height=30)
    step3_badge.pack(side="left")
    step3_badge.pack_propagate(False)
    ctk.CTkLabel(step3_badge, text="3", font=("Segoe UI", 12, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")
    ctk.CTkLabel(s3_header, text="  Output Configuration", font=("Segoe UI", 14, "bold"), 
                 text_color=COLORS['text_primary']).pack(side="left")
    
    save_folder_entry = ctk.StringVar()
    output_container = ctk.CTkFrame(section3, fg_color="transparent")
    output_container.pack(fill="x", padx=20, pady=(0, 8))
    
    ctk.CTkLabel(output_container, text="Output Folder", font=("Segoe UI", 11, "bold"), 
                 text_color=COLORS['text_secondary'], width=110, anchor="w").pack(side="left")
    ctk.CTkEntry(output_container, textvariable=save_folder_entry, height=42,
                 placeholder_text="Select destination folder...",
                 fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                 border_width=2, corner_radius=10, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, padx=(0, 10))
    ctk.CTkButton(output_container, text="Browse", height=42, width=100,
                  command=lambda: save_folder_entry.set(filedialog.askdirectory()),
                  fg_color=COLORS['dark_card_hover'], hover_color=COLORS['dark_border'],
                  corner_radius=10, font=("Segoe UI", 11, "bold")).pack(side="right")
    
    file_name_entry = ctk.StringVar()
    today_str = datetime.now().strftime("%d-%m-%Y")
    file_name_entry.set(f"Full-Merged-Certificate-{today_str}.pdf")
    
    filename_container = ctk.CTkFrame(section3, fg_color="transparent")
    filename_container.pack(fill="x", padx=20, pady=(0, 15))
    
    ctk.CTkLabel(filename_container, text="Filename", font=("Segoe UI", 11, "bold"), 
                 text_color=COLORS['text_secondary'], width=110, anchor="w").pack(side="left")
    ctk.CTkEntry(filename_container, textvariable=file_name_entry, height=42,
                 fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                 border_width=2, corner_radius=10, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True)
    
    # Action & Progress Section
    action_section = ctk.CTkFrame(tab1_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=2, border_color=COLORS['primary'])
    action_section.pack(fill="x", pady=(0, 10))
    
    action_inner = ctk.CTkFrame(action_section, fg_color="transparent")
    action_inner.pack(fill="x", padx=20, pady=20)
    
    progress_bar = ctk.CTkProgressBar(action_inner, height=10, corner_radius=5,
                                       fg_color=COLORS['dark_border'], progress_color=COLORS['primary'])
    progress_bar.set(0)
    progress_bar.pack(fill="x", pady=(0, 10))
    
    progress_label1 = ctk.CTkLabel(action_inner, text="Ready to process • Select files and click Start", 
                                   font=("Segoe UI", 11), text_color=COLORS['text_muted'])
    progress_label1.pack(pady=(0, 15))
    
    ctk.CTkButton(action_inner, text="▶  Start Processing", command=lambda: run_merge(), 
                  height=55, width=280, fg_color=COLORS['success'], hover_color=COLORS['success_hover'],
                  font=("Segoe UI", 16, "bold"), corner_radius=12).pack()
    
    def run_merge():
        frame = frame_entry.get()
        folder = cert_entry.get()
        output_folder = save_folder_entry.get()
        filename = file_name_entry.get().strip()

        if not (frame and folder and output_folder and filename):
            messagebox.showerror("Missing Information", "Please fill in all required fields.")
            return
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        output_path = os.path.join(output_folder, filename)
        progress_bar.configure(progress_color="#2196F3")
        progress_bar.set(0)
        progress_label1.configure(text="Initializing...", text_color="#2196F3")
        
        import threading
        def merge_thread():
            success = process_certificates(frame, folder, output_path, 
                                          lambda p: root.after(0, lambda: (progress_bar.set(p), 
                                                                           progress_label1.configure(text=f"Processing: {int(p*100)}%"))))
            root.after(0, lambda: finish_merge_ui(success, output_path))
        
        threading.Thread(target=merge_thread, daemon=True).start()

    def finish_merge_ui(success, output_path):
        if success:
            progress_bar.configure(progress_color="#4CAF50")
            progress_bar.set(1.0)
            progress_label1.configure(text="✓ Completed successfully!", text_color="#4CAF50")
            messagebox.showinfo("Success", f"Certificates merged successfully!\n\nSaved at:\n{output_path}")
        else:
            progress_bar.configure(progress_color="#f44336")
            progress_label1.configure(text="✗ Process failed", text_color="#f44336")
            messagebox.showerror("Error", "Failed to merge certificates. Please check your files and try again.")

    # ==== TAB 2: Sort by SR/SER ====
    tab2 = app.add("  🔢 Sort by SR/SER  ")
    tab2.configure(fg_color=COLORS['dark_card'])
    
    # Scrollable content
    tab2_scroll = ctk.CTkScrollableFrame(tab2, fg_color="transparent")
    tab2_scroll.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Header
    header2 = ctk.CTkFrame(tab2_scroll, fg_color="transparent")
    header2.pack(fill="x", pady=(0, 15))
    ctk.CTkLabel(header2, text="Sort Certificates by SR/SER Numbers", 
                 font=("Segoe UI", 20, "bold"), text_color=COLORS['text_primary']).pack(anchor="w")
    ctk.CTkLabel(header2, text="Automatically organize certificates by SR or SER reference (supports sr, SR, Sr, SER, ser, etc.)", 
                 font=("Segoe UI", 11), text_color=COLORS['text_muted']).pack(anchor="w", pady=(3, 0))
    
    # Input Section
    input_section = ctk.CTkFrame(tab2_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    input_section.pack(fill="x", pady=(0, 12))
    
    ctk.CTkLabel(input_section, text="📁 Source & Destination", 
                 font=("Segoe UI", 14, "bold"), text_color=COLORS['text_primary']).pack(fill="x", padx=20, pady=(15, 10))
    
    cert_sr_entry = ctk.StringVar()
    sr_input_container = ctk.CTkFrame(input_section, fg_color="transparent")
    sr_input_container.pack(fill="x", padx=20, pady=(0, 8))
    
    ctk.CTkLabel(sr_input_container, text="Certificates", 
                 font=("Segoe UI", 11, "bold"), text_color=COLORS['text_secondary'], width=100, anchor="w").pack(side="left")
    ctk.CTkEntry(sr_input_container, textvariable=cert_sr_entry, height=42,
                 placeholder_text="Select folder with certificates...",
                 fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                 border_width=2, corner_radius=10, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, padx=(0, 10))
    ctk.CTkButton(sr_input_container, text="Browse", height=42, width=100,
                  command=lambda: cert_sr_entry.set(filedialog.askdirectory()),
                  fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
                  corner_radius=10, font=("Segoe UI", 11, "bold")).pack(side="right")
    
    save_sr_folder = ctk.StringVar()
    sr_output_container = ctk.CTkFrame(input_section, fg_color="transparent")
    sr_output_container.pack(fill="x", padx=20, pady=(0, 15))
    
    ctk.CTkLabel(sr_output_container, text="Output", 
                 font=("Segoe UI", 11, "bold"), text_color=COLORS['text_secondary'], width=100, anchor="w").pack(side="left")
    ctk.CTkEntry(sr_output_container, textvariable=save_sr_folder, height=42,
                 placeholder_text="Select output folder...",
                 fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                 border_width=2, corner_radius=10, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, padx=(0, 10))
    ctk.CTkButton(sr_output_container, text="Browse", height=42, width=100,
                  command=lambda: save_sr_folder.set(filedialog.askdirectory()),
                  fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
                  corner_radius=10, font=("Segoe UI", 11, "bold")).pack(side="right")
    
    # SR Selection Section
    sr_section = ctk.CTkFrame(tab2_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    sr_section.pack(fill="both", expand=True, pady=(0, 12))
    
    ctk.CTkLabel(sr_section, text="🔍 SR/SER Numbers Found", 
                 font=("Segoe UI", 14, "bold"), text_color=COLORS['text_primary']).pack(fill="x", padx=20, pady=(15, 5))
    
    sr_data = {}
    
    # Control Panel
    control_panel = ctk.CTkFrame(sr_section, fg_color="transparent")
    control_panel.pack(fill="x", padx=20, pady=10)
    
    # Track selection state
    all_selected = tk.BooleanVar(value=True)
    
    def scan_sr_numbers():
        folder = cert_sr_entry.get()
        if not folder:
            messagebox.showerror("Error", "Please select a certificates folder first.")
            return
        
        for widget in scrollable_frame.winfo_children():
            widget.destroy()
        sr_data.clear()
        
        scan_status.configure(text="🔍 Scanning...", text_color="#2196F3")
        toggle_select_btn.configure(state="disabled")
        process_sr_button.configure(state="disabled")
        root.update_idletasks()
        
        import threading
        def scan_thread():
            sr_pages_dict = extract_all_sr_numbers(folder)
            root.after(0, lambda: display_sr_list(sr_pages_dict))
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def display_sr_list(sr_pages_dict):
        if not sr_pages_dict:
            scan_status.configure(text="⚠ No SR/SER numbers found", text_color="#ff9800")
            toggle_select_btn.configure(state="disabled")
            process_sr_button.configure(state="disabled")
            return
        
        sr_list = sorted(sr_pages_dict.keys())
        scan_status.configure(text=f"✓ Found {len(sr_list)} SR/SER numbers", text_color="#4CAF50")
        toggle_select_btn.configure(state="normal")
        process_sr_button.configure(state="normal")
        all_selected.set(True)
        toggle_select_btn.configure(text="☐ Deselect All")
        
        for sr in sr_list:
            var = tk.BooleanVar(value=True)
            sr_data[sr] = (sr_pages_dict[sr], var)
            
            cb_frame = ctk.CTkFrame(scrollable_frame, fg_color=("#f8f9fa", "#2d2d2d"), 
                                   corner_radius=8, height=50)
            cb_frame.pack(pady=5, padx=10, fill="x")
            cb_frame.pack_propagate(False)
            
            cb = ctk.CTkCheckBox(cb_frame, text=f"{sr}", variable=var, 
                                font=("Segoe UI", 12, "bold"),
                                checkbox_width=24, checkbox_height=24)
            cb.pack(side="left", padx=15, pady=10)
            
            ctk.CTkLabel(cb_frame, text=f"{len(sr_pages_dict[sr])} pages", 
                        font=("Segoe UI", 10), text_color="gray").pack(side="right", padx=15)
    
    def toggle_selection():
        if all_selected.get():
            # Currently all selected, so deselect all
            for sr, (pages, var) in sr_data.items():
                var.set(False)
            all_selected.set(False)
            toggle_select_btn.configure(text="☑ Select All")
        else:
            # Currently deselected, so select all
            for sr, (pages, var) in sr_data.items():
                var.set(True)
            all_selected.set(True)
            toggle_select_btn.configure(text="☐ Deselect All")
    
    ctk.CTkButton(control_panel, text="🔍 Scan for SR/SER Numbers", command=scan_sr_numbers,
                  height=40, width=180, fg_color="#2196F3", hover_color="#1976D2",
                  font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 10))
    
    toggle_select_btn = ctk.CTkButton(control_panel, text="☐ Deselect All", command=toggle_selection,
                                     height=40, width=140, state="disabled",
                                     fg_color="#757575", hover_color="#616161",
                                     font=("Segoe UI", 12, "bold"))
    toggle_select_btn.pack(side="left", padx=(0, 10))
    
    scan_status = ctk.CTkLabel(control_panel, text="Click 'Scan' to find SR/SER numbers", 
                               font=("Segoe UI", 11), text_color="gray")
    scan_status.pack(side="left", padx=15)
    
    # Process button in control panel
    process_sr_button = ctk.CTkButton(control_panel, text="▶ Start Process", 
                  height=40, width=150, fg_color="#4CAF50", hover_color="#45a049",
                  font=("Segoe UI", 12, "bold"), state="disabled")
    process_sr_button.pack(side="right", padx=0)
    
    # Scrollable SR List
    scrollable_frame = ctk.CTkScrollableFrame(sr_section, height=200,
                                              fg_color=COLORS['dark_input'],
                                              corner_radius=10)
    scrollable_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))
    
    # Progress Section
    progress_section2 = ctk.CTkFrame(tab2_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=2, border_color=COLORS['primary'])
    progress_section2.pack(fill="x", pady=(0, 10))
    
    progress_inner2 = ctk.CTkFrame(progress_section2, fg_color="transparent")
    progress_inner2.pack(fill="x", padx=20, pady=20)
    
    progress_bar2 = ctk.CTkProgressBar(progress_inner2, height=10, corner_radius=5,
                                        fg_color=COLORS['dark_border'], progress_color=COLORS['primary'])
    progress_bar2.set(0)
    progress_bar2.pack(fill="x", pady=(0, 10))
    
    progress_label2 = ctk.CTkLabel(progress_inner2, text="Ready to process • Select SR/SER numbers and click Start", 
                                   font=("Segoe UI", 11), text_color=COLORS['text_muted'])
    progress_label2.pack()

    def run_merge_by_sr():
        folder = cert_sr_entry.get()
        save_to = save_sr_folder.get()
        
        if not (folder and save_to):
            messagebox.showerror("Missing Information", "Please select both certificate and output folders.")
            return
        
        if not sr_data:
            messagebox.showwarning("No Data", "Please scan for SR/SER numbers first.")
            return
        
        selected_srs = [(sr, pages) for sr, (pages, var) in sr_data.items() if var.get()]
        
        if not selected_srs:
            messagebox.showwarning("No Selection", "Please select at least one SR/SER number to process.")
            return
        
        progress_bar2.configure(progress_color="#2196F3")
        progress_bar2.set(0)
        progress_label2.configure(text="Initializing...", text_color="#2196F3")
        
        import threading
        
        def process_thread():
            total = len(selected_srs)
            with ProcessPoolExecutor() as executor:
                futures = []
                for sr, pages in selected_srs:
                    futures.append(executor.submit(merge_sr_worker, sr, pages, folder, save_to))
                
                completed = 0
                for future in as_completed(futures):
                    completed += 1
                    progress = completed / total
                    root.after(0, lambda p=progress, c=completed, t=total: 
                              (progress_bar2.set(p), 
                               progress_label2.configure(text=f"Processing: {c}/{t} SR/SER numbers ({int(p*100)}%)")))
                    
            root.after(0, lambda: finish_merge_sr(total))

        def finish_merge_sr(count):
            progress_bar2.configure(progress_color="#4CAF50")
            progress_bar2.set(1.0)
            progress_label2.configure(text=f"✓ Successfully processed {count} SR/SER numbers!", text_color="#4CAF50")
            messagebox.showinfo("Success", f"Successfully processed {count} SR/SER numbers!\n\nFiles saved in:\n{save_to}")


    # ==== TAB 3: Merge PDFs ====
    tab3 = app.add("  📑 Merge PDFs  ")
    tab3.configure(fg_color=COLORS['dark_card'])
    
    # Scrollable content
    tab3_scroll = ctk.CTkScrollableFrame(tab3, fg_color="transparent")
    tab3_scroll.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Header
    header3 = ctk.CTkFrame(tab3_scroll, fg_color="transparent")
    header3.pack(fill="x", pady=(0, 15))
    ctk.CTkLabel(header3, text="Quick PDF Merge", 
                 font=("Segoe UI", 20, "bold"), text_color=COLORS['text_primary']).pack(anchor="w")
    ctk.CTkLabel(header3, text="Combine multiple PDF files into one document - drag to reorder", 
                 font=("Segoe UI", 11), text_color=COLORS['text_muted']).pack(anchor="w", pady=(3, 0))
    
    pdf_files_list = []
    
    # File Management Section
    file_section = ctk.CTkFrame(tab3_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    file_section.pack(fill="both", expand=True, pady=(0, 12))
    
    # Control buttons
    control_bar = ctk.CTkFrame(file_section, fg_color=COLORS['dark_card_hover'], corner_radius=10)
    control_bar.pack(fill="x", padx=15, pady=(15, 10))
    
    control_inner = ctk.CTkFrame(control_bar, fg_color="transparent")
    control_inner.pack(fill="x", padx=12, pady=10)
    
    def add_pdf_files():
        files = filedialog.askopenfilenames(
            title="Select PDF Files",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")]
        )
        for file in files:
            if file not in pdf_files_list:
                pdf_files_list.append(file)
        update_files_display()
    
    def add_folder_pdfs():
        folder = filedialog.askdirectory(title="Select Folder with PDFs")
        if folder:
            for f in sorted(os.listdir(folder)):
                if f.lower().endswith('.pdf'):
                    full_path = os.path.join(folder, f)
                    if full_path not in pdf_files_list:
                        pdf_files_list.append(full_path)
            update_files_display()
    
    def clear_all_files():
        if pdf_files_list:
            if messagebox.askyesno("Confirm", "Remove all files from the list?"):
                pdf_files_list.clear()
                update_files_display()
    
    ctk.CTkButton(control_inner, text="➕ Add Files", command=add_pdf_files,
                  height=40, width=130, fg_color=COLORS['primary'], hover_color=COLORS['primary_hover'],
                  corner_radius=10, font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
    
    ctk.CTkButton(control_inner, text="📁 Add Folder", command=add_folder_pdfs,
                  height=40, width=130, fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
                  corner_radius=10, font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
    
    ctk.CTkButton(control_inner, text="🗑 Clear All", command=clear_all_files,
                  height=40, width=110, fg_color=COLORS['danger'], hover_color=COLORS['danger_hover'],
                  corner_radius=10, font=("Segoe UI", 12, "bold")).pack(side="left")
    
    files_count_label = ctk.CTkLabel(control_inner, text="0 files", 
                                     font=("Segoe UI", 12, "bold"), text_color=COLORS['accent'])
    files_count_label.pack(side="right", padx=10)
    
    # Files display
    files_display_frame = ctk.CTkScrollableFrame(file_section, height=180,
                                                  fg_color=COLORS['dark_input'],
                                                  corner_radius=10)
    files_display_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
    
    def update_files_display():
        for widget in files_display_frame.winfo_children():
            widget.destroy()
        
        if not pdf_files_list:
            placeholder = ctk.CTkLabel(files_display_frame, 
                                      text="No files added yet\n\nClick 'Add Files' to get started",
                                      font=("Segoe UI", 12), text_color="gray")
            placeholder.pack(pady=50)
        else:
            for idx, file_path in enumerate(pdf_files_list):
                file_frame = ctk.CTkFrame(files_display_frame, 
                                         fg_color=("#f8f9fa", "#2d2d2d"), 
                                         corner_radius=8, height=60)
                file_frame.pack(pady=5, padx=10, fill="x")
                file_frame.pack_propagate(False)
                
                # Number badge
                num_label = ctk.CTkLabel(file_frame, text=str(idx+1), 
                                        font=("Segoe UI", 14, "bold"),
                                        fg_color=("#2196F3", "#1976D2"),
                                        corner_radius=20, width=40, height=40)
                num_label.pack(side="left", padx=15, pady=10)
                
                # File info
                info_frame = ctk.CTkFrame(file_frame, fg_color="transparent")
                info_frame.pack(side="left", fill="both", expand=True, padx=10)
                
                filename = os.path.basename(file_path)
                if len(filename) > 50:
                    filename = filename[:47] + "..."
                
                ctk.CTkLabel(info_frame, text=filename, 
                           font=("Segoe UI", 11, "bold"), anchor="w").pack(anchor="w", pady=(8, 2))
                
                file_dir = os.path.dirname(file_path)
                if len(file_dir) > 60:
                    file_dir = "..." + file_dir[-57:]
                ctk.CTkLabel(info_frame, text=file_dir, 
                           font=("Segoe UI", 9), text_color="gray", anchor="w").pack(anchor="w")
                
                # Action buttons
                button_frame = ctk.CTkFrame(file_frame, fg_color="transparent")
                button_frame.pack(side="right", padx=10)
                
                def move_up(index=idx):
                    if index > 0:
                        pdf_files_list[index], pdf_files_list[index-1] = pdf_files_list[index-1], pdf_files_list[index]
                        update_files_display()
                
                def move_down(index=idx):
                    if index < len(pdf_files_list) - 1:
                        pdf_files_list[index], pdf_files_list[index+1] = pdf_files_list[index+1], pdf_files_list[index]
                        update_files_display()
                
                def remove_file(index=idx):
                    pdf_files_list.pop(index)
                    update_files_display()
                
                if idx > 0:
                    ctk.CTkButton(button_frame, text="▲", command=move_up, 
                                width=35, height=35, fg_color="#757575", hover_color="#616161").pack(side="left", padx=2)
                
                if idx < len(pdf_files_list) - 1:
                    ctk.CTkButton(button_frame, text="▼", command=move_down, 
                                width=35, height=35, fg_color="#757575", hover_color="#616161").pack(side="left", padx=2)
                
                ctk.CTkButton(button_frame, text="✕", command=remove_file, 
                            width=35, height=35, fg_color="#f44336", hover_color="#d32f2f").pack(side="left", padx=2)
        
        # Update count
        count = len(pdf_files_list)
        files_count_label.configure(text=f"{count} file{'s' if count != 1 else ''} selected")
    
    # Output section
    output_section3 = ctk.CTkFrame(tab3_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=1, border_color=COLORS['dark_border'])
    output_section3.pack(fill="x", pady=(0, 12))
    
    ctk.CTkLabel(output_section3, text="📄 Output Settings", 
                 font=("Segoe UI", 14, "bold"), text_color=COLORS['text_primary']).pack(fill="x", padx=20, pady=(15, 10))
    
    merge_output_var = ctk.StringVar()
    today_str = datetime.now().strftime("%d-%m-%Y")
    merge_output_var.set(f"Merged-PDF-{today_str}.pdf")
    
    filename_row = ctk.CTkFrame(output_section3, fg_color="transparent")
    filename_row.pack(fill="x", padx=20, pady=(0, 8))
    
    ctk.CTkLabel(filename_row, text="Filename", 
                 font=("Segoe UI", 11, "bold"), text_color=COLORS['text_secondary'], width=100, anchor="w").pack(side="left")
    ctk.CTkEntry(filename_row, textvariable=merge_output_var, height=42,
                 fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                 border_width=2, corner_radius=10, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True)
    
    merge_output_folder = ctk.StringVar()
    
    folder_row = ctk.CTkFrame(output_section3, fg_color="transparent")
    folder_row.pack(fill="x", padx=20, pady=(0, 15))
    
    ctk.CTkLabel(folder_row, text="Location", 
                 font=("Segoe UI", 11, "bold"), text_color=COLORS['text_secondary'], width=100, anchor="w").pack(side="left")
    
    ctk.CTkEntry(folder_row, textvariable=merge_output_folder, height=42,
                 placeholder_text="Select output folder...",
                 fg_color=COLORS['dark_input'], border_color=COLORS['dark_border'],
                 border_width=2, corner_radius=10, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, padx=(0, 10))
    
    ctk.CTkButton(folder_row, text="Browse", 
                  command=lambda: merge_output_folder.set(filedialog.askdirectory(title="Select Output Location")), 
                  height=42, width=100, fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
                  corner_radius=10, font=("Segoe UI", 11, "bold")).pack(side="right")
    
    # Action & Progress Section
    action_section3 = ctk.CTkFrame(tab3_scroll, fg_color=COLORS['dark_bg'], corner_radius=12, border_width=2, border_color=COLORS['purple'])
    action_section3.pack(fill="x", pady=(0, 10))
    
    action_inner3 = ctk.CTkFrame(action_section3, fg_color="transparent")
    action_inner3.pack(fill="x", padx=20, pady=20)
    
    progress_bar3 = ctk.CTkProgressBar(action_inner3, height=10, corner_radius=5,
                                        fg_color=COLORS['dark_border'], progress_color=COLORS['purple'])
    progress_bar3.set(0)
    progress_bar3.pack(fill="x", pady=(0, 10))
    
    progress_label3 = ctk.CTkLabel(action_inner3, text="Ready to merge • Add files and click Merge", 
                                   font=("Segoe UI", 11), text_color=COLORS['text_muted'])
    progress_label3.pack(pady=(0, 15))
    
    ctk.CTkButton(action_inner3, text="▶  Merge PDFs", command=lambda: run_merge_pdfs(), 
                  height=55, width=280, fg_color=COLORS['purple'], hover_color=COLORS['purple_hover'],
                  font=("Segoe UI", 16, "bold"), corner_radius=12).pack()
    
    def run_merge_pdfs():
        if not pdf_files_list:
            messagebox.showerror("No Files", "Please add at least one PDF file to merge.")
            return
        
        output_folder = merge_output_folder.get()
        if not output_folder:
            messagebox.showerror("No Location", "Please select an output location.")
            return
        
        output_filename = merge_output_var.get().strip()
        if not output_filename:
            messagebox.showerror("No Filename", "Please enter an output filename.")
            return
        
        if not output_filename.lower().endswith(".pdf"):
            output_filename += ".pdf"
        
        output_path = os.path.join(output_folder, output_filename)
        
        progress_bar3.configure(progress_color="#2196F3")
        progress_bar3.set(0)
        progress_label3.configure(text="Merging files...", text_color="#2196F3")
        
        import threading
        
        def merge_thread():
            try:
                output = fitz.open()
                total = len(pdf_files_list)
                
                for idx, pdf_path in enumerate(pdf_files_list):
                    if os.path.exists(pdf_path):
                        doc = fitz.open(pdf_path)
                        output.insert_pdf(doc)
                        doc.close()
                        progress = (idx + 1) / total
                        root.after(0, lambda p=progress, i=idx+1, t=total: 
                                  (progress_bar3.set(p), 
                                   progress_label3.configure(text=f"Merging: {i}/{t} files ({int(p*100)}%)")))
                
                output.save(output_path)
                output.close()
                root.after(0, lambda: finish_merge_pdfs(True, output_path))
            except Exception as e:
                print(f"Error: {e}")
                root.after(0, lambda: finish_merge_pdfs(False, None))
        
        def finish_merge_pdfs(success, path):
            if success:
                progress_bar3.configure(progress_color="#4CAF50")
                progress_bar3.set(1.0)
                progress_label3.configure(text="✓ Merge completed successfully!", text_color="#4CAF50")
                messagebox.showinfo("Success", f"PDFs merged successfully!\n\nSaved at:\n{path}")
            else:
                progress_bar3.configure(progress_color="#f44336")
                progress_label3.configure(text="✗ Merge failed", text_color="#f44336")
                messagebox.showerror("Error", "Failed to merge PDFs. Please check your files and try again.")
        
        threading.Thread(target=merge_thread, daemon=True).start()
    
    # Initialize display
    update_files_display()

    # ==== Enhanced Footer ====
    footer = ctk.CTkFrame(root, fg_color=COLORS['header_bg'], height=45, corner_radius=0)
    footer.pack(fill="x", side="bottom", padx=0, pady=0)
    footer.pack_propagate(False)
    
    current_year = datetime.now().year
    ctk.CTkLabel(footer, text=f" {current_year} Sama Karbala Company  •  Central Poultry Lab  •  All Rights Reserved", 
                 text_color=COLORS['text_muted'], font=("Segoe UI", 10)).pack(pady=12)

    root.mainloop()