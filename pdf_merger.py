"""
PDF Merger GUI – Combine multiple PDF files into one in any order.
Requires: pip install pypdf
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pypdf import PdfReader, PdfWriter
from pathlib import Path


class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger")
        self.root.geometry("700x520")
        self.root.resizable(True, True)
        self.root.configure(bg="#f0f0f0")

        self.files: list[str] = []

        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title
        tk.Label(
            self.root, text="PDF Merger", font=("Segoe UI", 18, "bold"),
            bg="#f0f0f0", fg="#333"
        ).pack(pady=(12, 4))

        tk.Label(
            self.root,
            text="Add PDFs, reorder them, then merge into a single file.",
            font=("Segoe UI", 10), bg="#f0f0f0", fg="#666"
        ).pack()

        # ── Button bar ───────────────────────────────────────────────
        btn_frame = tk.Frame(self.root, bg="#f0f0f0")
        btn_frame.pack(fill="x", padx=16, pady=(10, 4))

        btn_style = dict(font=("Segoe UI", 10), relief="groove", bd=1, padx=10, pady=4)

        tk.Button(btn_frame, text="➕ Add Files", command=self._add_files,
                  bg="#4CAF50", fg="white", **btn_style).pack(side="left", padx=(0, 6))
        tk.Button(btn_frame, text="🗑 Remove Selected", command=self._remove_selected,
                  bg="#f44336", fg="white", **btn_style).pack(side="left", padx=(0, 6))
        tk.Button(btn_frame, text="⬆ Move Up", command=self._move_up,
                  bg="#2196F3", fg="white", **btn_style).pack(side="left", padx=(0, 6))
        tk.Button(btn_frame, text="⬇ Move Down", command=self._move_down,
                  bg="#2196F3", fg="white", **btn_style).pack(side="left", padx=(0, 6))
        tk.Button(btn_frame, text="🧹 Clear All", command=self._clear_all,
                  bg="#FF9800", fg="white", **btn_style).pack(side="left")

        # ── File list ────────────────────────────────────────────────
        list_frame = tk.Frame(self.root, bg="#f0f0f0")
        list_frame.pack(fill="both", expand=True, padx=16, pady=6)

        columns = ("#", "File Name", "Pages", "Full Path")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings",
                                 selectmode="extended", height=14)

        self.tree.heading("#", text="#")
        self.tree.heading("File Name", text="File Name")
        self.tree.heading("Pages", text="Pages")
        self.tree.heading("Full Path", text="Full Path")

        self.tree.column("#", width=40, anchor="center", stretch=False)
        self.tree.column("File Name", width=220)
        self.tree.column("Pages", width=55, anchor="center", stretch=False)
        self.tree.column("Full Path", width=340)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ── Merge button ─────────────────────────────────────────────
        tk.Button(
            self.root, text="📄  Merge PDFs", command=self._merge,
            font=("Segoe UI", 13, "bold"), bg="#7B1FA2", fg="white",
            relief="groove", bd=1, padx=20, pady=8
        ).pack(pady=(6, 14))

    # ── Actions ───────────────────────────────────────────────────────
    def _add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF Files", "*.pdf")],
        )
        for p in paths:
            if p not in self.files:
                self.files.append(p)
        self._refresh_list()

    def _remove_selected(self):
        selected = self.tree.selection()
        if not selected:
            return
        indices = sorted(
            (int(self.tree.item(s)["values"][0]) - 1 for s in selected),
            reverse=True,
        )
        for i in indices:
            self.files.pop(i)
        self._refresh_list()

    def _move_up(self):
        selected = self.tree.selection()
        if not selected:
            return
        indices = sorted(int(self.tree.item(s)["values"][0]) - 1 for s in selected)
        if indices[0] == 0:
            return
        for i in indices:
            self.files[i - 1], self.files[i] = self.files[i], self.files[i - 1]
        self._refresh_list()
        # Re-select moved items
        for child in self.tree.get_children():
            idx = int(self.tree.item(child)["values"][0]) - 1
            if idx in [i - 1 for i in indices]:
                self.tree.selection_add(child)

    def _move_down(self):
        selected = self.tree.selection()
        if not selected:
            return
        indices = sorted(
            (int(self.tree.item(s)["values"][0]) - 1 for s in selected),
            reverse=True,
        )
        if indices[0] == len(self.files) - 1:
            return
        for i in indices:
            self.files[i + 1], self.files[i] = self.files[i], self.files[i + 1]
        self._refresh_list()
        # Re-select moved items
        for child in self.tree.get_children():
            idx = int(self.tree.item(child)["values"][0]) - 1
            if idx in [i + 1 for i in indices]:
                self.tree.selection_add(child)

    def _clear_all(self):
        self.files.clear()
        self._refresh_list()

    def _refresh_list(self):
        self.tree.delete(*self.tree.get_children())
        for idx, path in enumerate(self.files, start=1):
            name = Path(path).name
            try:
                pages = len(PdfReader(path).pages)
            except Exception:
                pages = "?"
            self.tree.insert("", "end", values=(idx, name, pages, path))

    # ── Merge logic ───────────────────────────────────────────────────
    def _merge(self):
        if len(self.files) < 2:
            messagebox.showwarning("Not enough files",
                                   "Please add at least 2 PDF files to merge.")
            return

        output_path = filedialog.asksaveasfilename(
            title="Save merged PDF as",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
        )
        if not output_path:
            return

        try:
            writer = PdfWriter()
            for path in self.files:
                reader = PdfReader(path)
                for page in reader.pages:
                    writer.add_page(page)

            with open(output_path, "wb") as f:
                writer.write(f)

            messagebox.showinfo("Success",
                                f"Merged {len(self.files)} PDFs into:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to merge PDFs:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    PDFMergerApp(root)
    root.mainloop()
