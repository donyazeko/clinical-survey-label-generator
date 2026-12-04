"""
Clinical Survey Label Generator - GUI
Developer: Donya Zekavat
Description: Offline desktop GUI for generating QR-coded survey labels.
"""
import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

from core import generate_label, cleanup_temp_files


class LabelGeneratorApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Clinical Survey Label Generator")
        self.root.geometry("540x610")
        self.root.resizable(False, False)

        style = ttk.Style()
        style.theme_use("clam")
        self._setup_pink_style(style)

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="Study Survey Label Maker",
            font=("Helvetica", 16, "bold"),
            foreground="#AD1457",
        )
        title_label.pack(pady=(0, 15))

        fields_frame = ttk.LabelFrame(
            main_frame, text=" Subject & Survey Input ", padding="15"
        )
        fields_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(
            fields_frame,
            text="Subject ID:",
            font=("Helvetica", 10, "bold"),
        ).pack(anchor=tk.W, pady=(5, 2))
        self.subject_id_entry = ttk.Entry(fields_frame, font=("Helvetica", 11))
        self.subject_id_entry.pack(fill=tk.X, pady=(0, 10))
        self.subject_id_entry.focus()

        ttk.Label(
            fields_frame,
            text="Survey URL:",
            font=("Helvetica", 10, "bold"),
        ).pack(anchor=tk.W, pady=(5, 2))
        self.survey_url_entry = ttk.Entry(fields_frame, font=("Helvetica", 11))
        self.survey_url_entry.pack(fill=tk.X, pady=(0, 5))

        self.generate_btn = ttk.Button(
            main_frame,
            text="Generate Label",
            style="Accent.TButton",
            command=self.handle_generate,
        )
        self.generate_btn.pack(fill=tk.X, pady=(10, 15))

        preview_frame = ttk.LabelFrame(
            main_frame, text=" Label Preview ", padding="10"
        )
        preview_frame.pack(fill=tk.BOTH, expand=True)

        self.preview_canvas = tk.Label(
            preview_frame,
            text="No label generated yet",
            fg="gray",
            bg="#FAFAFA",
        )
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)

        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(fill=tk.X, pady=(15, 0))

        self.open_folder_btn = ttk.Button(
            footer_frame,
            text="Open Labels Folder",
            command=self.open_output_dir,
        )
        self.open_folder_btn.pack(side=tk.RIGHT)

        credit_label = ttk.Label(
            footer_frame,
            text="Developed by Donya Zekavat",
            font=("Helvetica", 9, "italic"),
            foreground="#555555",
        )
        credit_label.pack(side=tk.LEFT, anchor=tk.S)

    def _setup_pink_style(self, style):
        BG_PINK = "#FFF5F7"
        self.root.configure(bg=BG_PINK)
        style.configure(".", background=BG_PINK)
        style.configure("TLabelframe", background=BG_PINK, borderColor="#F8BBD0")
        style.configure("TLabelframe.Label", background=BG_PINK, foreground="#AD1457")
        style.configure("TLabel", background=BG_PINK)
        style.configure(
            "Accent.TButton",
            background="#EC407A",
            foreground="white",
            font=("Helvetica", 11, "bold"),
            padding=6,
        )
        style.map("Accent.TButton", background=[("active", "#D81B60")])

    def ask_longitudinal_timepoint(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Select Timepoint")
        dialog.geometry("320x180")
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.configure(bg="#FFF5F7")

        ttk.Label(
            dialog,
            text="Select Measurement Timepoint:",
            font=("Helvetica", 11, "bold"),
            foreground="#AD1457",
        ).pack(pady=(15, 10))

        selected_tp = tk.StringVar(value="")
        tp_frame = ttk.Frame(dialog)
        tp_frame.pack(pady=5)

        for tp in ["T0", "T15", "T30", "FU3"]:
            rb = ttk.Radiobutton(
                tp_frame,
                text=tp,
                value=tp,
                variable=selected_tp,
            )
            rb.pack(side=tk.LEFT, padx=5)

        def on_confirm():
            if not selected_tp.get():
                messagebox.showwarning("Warning", "Please select a timepoint!", parent=dialog)
            else:
                dialog.destroy()

        btn = ttk.Button(
            dialog,
            text="Confirm",
            style="Accent.TButton",
            command=on_confirm,
        )
        btn.pack(pady=15)

        self.root.wait_window(dialog)
        return selected_tp.get()

    def handle_generate(self):
        subject_id = self.subject_id_entry.get().strip()
        survey_url = self.survey_url_entry.get().strip()

        timepoint = ""
        if subject_id.upper().startswith("LON"):
            timepoint = self.ask_longitudinal_timepoint()
            if not timepoint:
                return

        try:
            output_path = generate_label(
                subject_id=subject_id,
                survey_url=survey_url,
                timepoint=timepoint,
            )

            img = Image.open(output_path)
            img.thumbnail((460, 200))
            self.tk_image = ImageTk.PhotoImage(img)

            self.preview_canvas.config(image=self.tk_image, text="")
            messagebox.showinfo("Success", "Label generated successfully!")

        except ValueError as val_err:
            messagebox.showwarning("Input Error", str(val_err))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate label:\n{str(e)}")

    def open_output_dir(self):
        output_dir = os.path.abspath("printed_labels")
        os.makedirs(output_dir, exist_ok=True)

        if sys.platform == "win32":
            os.startfile(output_dir)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", output_dir])
        else:
            subprocess.Popen(["xdg-open", output_dir])

    def on_closing(self):
        cleanup_temp_files()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = LabelGeneratorApp(root)
    root.mainloop()
