import os
import tkinter as tk
from tkinter import filedialog, messagebox

from pypdf import PdfWriter


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger")
        self.root.geometry("620x430")
        self.root.resizable(False, False)

        self.pdf_paths = []

        title = tk.Label(root, text="PDF Merger", font=("Segoe UI", 18, "bold"))
        title.pack(pady=(16, 10))

        list_frame = tk.Frame(root)
        list_frame.pack(fill="both", expand=True, padx=20)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.file_list = tk.Listbox(
            list_frame,
            selectmode="single",
            height=12,
            yscrollcommand=scrollbar.set,
        )
        self.file_list.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.file_list.yview)

        button_frame = tk.Frame(root)
        button_frame.pack(pady=12)

        tk.Button(button_frame, text="Add PDFs", width=12, command=self.add_pdfs).grid(
            row=0, column=0, padx=5
        )
        tk.Button(
            button_frame, text="Move Up", width=12, command=self.move_up
        ).grid(row=0, column=1, padx=5)
        tk.Button(
            button_frame, text="Move Down", width=12, command=self.move_down
        ).grid(row=0, column=2, padx=5)
        tk.Button(
            button_frame, text="Remove", width=12, command=self.remove_pdf
        ).grid(row=0, column=3, padx=5)

        tk.Button(
            root,
            text="Merge PDFs",
            width=18,
            height=2,
            bg="#2563eb",
            fg="white",
            command=self.merge_pdfs,
        ).pack(pady=(0, 16))

        self.add_default_pdfs()

    def add_default_pdfs(self):
        for filename in ("sales.pdf", "employee.pdf"):
            path = os.path.join(BASE_DIR, filename)
            if os.path.isfile(path):
                self.add_pdf(path)

    def add_pdf(self, path):
        if path not in self.pdf_paths:
            self.pdf_paths.append(path)
            self.file_list.insert("end", os.path.basename(path))

    def add_pdfs(self):
        paths = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        for path in paths:
            self.add_pdf(path)

    def remove_pdf(self):
        selection = self.file_list.curselection()
        if selection:
            index = selection[0]
            self.pdf_paths.pop(index)
            self.file_list.delete(index)

    def move_up(self):
        selection = self.file_list.curselection()
        if not selection:
            return

        index = selection[0]
        if index == 0:
            return

        self.pdf_paths[index], self.pdf_paths[index - 1] = (
            self.pdf_paths[index - 1],
            self.pdf_paths[index],
        )
        self.file_list.delete(index)
        self.file_list.insert(index - 1, os.path.basename(self.pdf_paths[index - 1]))
        self.file_list.selection_set(index - 1)

    def move_down(self):
        selection = self.file_list.curselection()
        if not selection:
            return

        index = selection[0]
        if index >= len(self.pdf_paths) - 1:
            return

        self.pdf_paths[index], self.pdf_paths[index + 1] = (
            self.pdf_paths[index + 1],
            self.pdf_paths[index],
        )
        self.file_list.delete(index)
        self.file_list.insert(index + 1, os.path.basename(self.pdf_paths[index + 1]))
        self.file_list.selection_set(index + 1)

    def merge_pdfs(self):
        if not self.pdf_paths:
            messagebox.showwarning("No PDFs", "Add at least one PDF to merge.")
            return

        output_path = filedialog.asksaveasfilename(
            title="Save merged PDF",
            initialdir=BASE_DIR,
            initialfile="merged.pdf",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not output_path:
            return

        try:
            merger = PdfWriter()
            for pdf_path in self.pdf_paths:
                merger.append(pdf_path)
            merger.write(output_path)
            merger.close()
        except Exception as exc:
            messagebox.showerror("Merge failed", str(exc))
            return

        messagebox.showinfo(
            "Merge complete",
            f"{len(self.pdf_paths)} PDFs merged successfully.\n\nSaved to:\n{output_path}",
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()
