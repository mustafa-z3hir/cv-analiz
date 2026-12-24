import os
import re
import pdfplumber
import docx
import shutil
import customtkinter as ctk
from tkinter import filedialog, messagebox
from rapidfuzz import process, fuzz

class ResultDisplay(ctk.CTkToplevel):
    def __init__(self, data, title_text):
        super().__init__()
        self.title(title_text)
        self.geometry("850x500")
        
        self.textbox = ctk.CTkTextbox(self, font=("Consolas", 12), width=810, height=460)
        self.textbox.pack(padx=20, pady=20)
        
        header = f"{'ADAY / DOSYA':<30} | {'TECRÜBE':<12} | {'DETAYLI ANALİZ'}\n"
        self.textbox.insert("end", header + "="*90 + "\n")
        
        for entry in data:
            self.textbox.insert("end", entry + "\n" + "-"*90 + "\n")

class SmartCVEngine(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("DataScanner Pro v3.0")
        self.geometry("700x550")
        ctk.set_appearance_mode("dark")
        
        self.header = ctk.CTkLabel(self, text="CV ANALİZ VE FİLTRELEME SİSTEMİ", font=("Roboto", 22, "bold"))
        self.header.pack(pady=25)

        self.kw_entry = ctk.CTkEntry(self, placeholder_text="Aranacak Özellikler (virgülle ayırın)", width=500)
        self.kw_entry.pack(pady=10)
        self.kw_entry.insert(0, "react, golang, redis, docker")

        self.limit_entry = ctk.CTkEntry(self, placeholder_text="Minimum Tecrübe (Gün)", width=500)
        self.limit_entry.pack(pady=10)
        self.limit_entry.insert(0, "1")

        self.btn = ctk.CTkButton(self, text="ANALİZİ BAŞLAT", command=self.run_analysis, height=45, fg_color="#2b719e")
        self.btn.pack(pady=30)

        self.status_label = ctk.CTkLabel(self, text="Sistem Hazır", text_color="gray")
        self.status_label.pack()

    def smart_match(self, text, keywords):
        found = []
        words = text.split()
        for kw in keywords:
            match = process.extractOne(kw, words, scorer=fuzz.WRatio)
            if match and match[1] > 85:
                found.append(kw)
        return found

    def parse_file(self, path):
        content = ""
        try:
            if path.lower().endswith(".pdf"):
                with pdfplumber.open(path) as pdf:
                    content = " ".join([p.extract_text() for p in pdf.pages if p.extract_text()])
            elif path.lower().endswith(".docx"):
                doc = docx.Document(path)
                content = " ".join([p.text for p in doc.paragraphs])
            elif path.lower().endswith(".txt"):
                for enc in ['utf-8', 'latin-1', 'cp1254']:
                    try:
                        with open(path, "r", encoding=enc) as f:
                            content = f.read()
                            break
                    except: continue
        except: pass
        return content.lower()

    def run_analysis(self):
        files = filedialog.askopenfilenames(title="Dosyaları Seçin", filetypes=[("Belgeler", "*.pdf *.docx *.txt")])
        if not files: return

        target_kws = [k.strip().lower() for k in self.kw_entry.get().split(",") if k.strip()]
        min_days = int(self.limit_entry.get())
        
        root = os.path.dirname(os.path.abspath(__file__))
        out_ok = os.path.join(root, "SONUCLAR", "UYGUN")
        out_no = os.path.join(root, "SONUCLAR", "ELENEN")
        for p in [out_ok, out_no]: os.makedirs(p, exist_ok=True)

        ok_list, no_list = [], []

        for f in files:
            fname = os.path.basename(f)
            text = self.parse_file(f)
            
            # --- GARANTİ TECRÜBE HESAPLAMA ---
            days = 0
            # Metni kelimelere bölüyoruz
            words = text.replace('\n', ' ').split()
            
            for i in range(len(words)):
                word = words[i]
                # Eğer kelime sadece rakamlardan oluşuyorsa
                if word.isdigit():
                    num = int(word)
                    # Bir sonraki kelimeye bakıyoruz (ay, yıl, hafta vb.)
                    if i + 1 < len(words):
                        next_word = words[i+1].lower()
                        if 'ay' in next_word: days += num * 30
                        elif 'yil' in next_word or 'yıl' in next_word: days += num * 365
                        elif 'hafta' in next_word: days += num * 7
                        elif 'gün' in next_word or 'gun' in next_word: days += num
            # ---------------------------------

            found = self.smart_match(text, target_kws) if target_kws else ["FİLTRE YOK"]
            is_ok = days >= min_days and (not target_kws or len(found) > 0)

            if is_ok:
                shutil.copy(f, os.path.join(out_ok, fname))
                ok_list.append(f"{fname[:30]:<30} | {days:<12} | Eşleşenler: {', '.join(found)}")
            else:
                shutil.copy(f, os.path.join(out_no, fname))
                reason = "Düşük Tecrübe" if days < min_days else "Özellikler Uyuşmadı"
                extra = f" (Sistem {days} gün buldu)" if days > 0 else " (Tecrübe bulunamadı)"
                no_list.append(f"{fname[:30]:<30} | {days:<12} | NEDEN: {reason}{extra}")
            
            self.update_idletasks()

        ResultDisplay(ok_list, "UYGUN ADAYLAR")
        ResultDisplay(no_list, "ELENEN ADAYLAR")
        messagebox.showinfo("İşlem Tamamlandı", f"{len(files)} adet CV analiz edildi.")

if __name__ == "__main__":
    app = SmartCVEngine()
    app.mainloop()