
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json, math, os

APP_TITLE = "PWL Checker (FAA C-110, Table 1 Lookup)"
APP_FOOTNOTE = (
    "Uses external pwl_table.json for Q→P lookups per FAA C-110 Table 1.\n"
    "Prepared By: "
    "Bikalp Ghimire (Contact No.: 9860477581; Email: bikalp.pumori@gmail.com)"

)

DEFAULT_TABLE_PATH = "pwl_table.json"

def mean_and_sample_std(values):
    n = len(values)
    if n < 2:
        raise ValueError("At least two samples required to compute sample standard deviation.")
    mu = sum(values) / n
    var = sum((x - mu) ** 2 for x in values) / (n - 1)
    return mu, var ** 0.5

def parse_samples(text):
    raw = text.replace(",", " ").split()
    try:
        vals = [float(x) for x in raw]
    except ValueError:
        raise ValueError("Sample data contains non-numeric value(s).")
    if len(vals) < 2:
        raise ValueError("Enter at least two sample values.")
    return vals

def load_table(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Table file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Invalid table format (root must be a JSON object).")
    return data

def table_lookup(q, n, table):
    """
    Unified lookup using the full Table 1 (negative and positive Q thresholds in JSON).
    Rule: return the P corresponding to the first tabulated Q >= q.
    """
    n_key = str(n)
    if n_key not in table:
        raise ValueError(f"n={n} not supported in the table. Available: {', '.join(sorted(table.keys()))}")
    sub = table[n_key]
    if "q_to_p" not in sub or not isinstance(sub["q_to_p"], dict):
        raise ValueError(f"Table for n={n} missing 'q_to_p' mapping.")

    items = sorted(((float(k), int(v)) for k,v in sub["q_to_p"].items()), key=lambda x: x[0])
    for q_key, p in items:
        if q_key >= q:
            return p
    # If q is above largest threshold, return the last (highest) P
    return items[-1][1]

class PWLApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("900x720")
        self.table = None
        self.table_path = DEFAULT_TABLE_PATH
        self._build_ui()
        self._load_default_table()

    def _build_ui(self):
        pad = 8

        # Table controls
        frm_tbl = ttk.LabelFrame(self, text="Table 1 (Q→P) File")
        frm_tbl.pack(fill="x", padx=pad, pady=(pad, 0))

        self.var_table_path = tk.StringVar(value=self.table_path)
        ttk.Entry(frm_tbl, textvariable=self.var_table_path).pack(side="left", fill="x", expand=True, padx=pad, pady=pad)
        ttk.Button(frm_tbl, text="Browse...", command=self.on_browse).pack(side="left", padx=(0, pad), pady=pad)
        ttk.Button(frm_tbl, text="Reload", command=self.on_reload).pack(side="left", padx=(0, pad), pady=pad)

        # Test type
        frm_type = ttk.LabelFrame(self, text="Test Type")
        frm_type.pack(fill="x", padx=pad, pady=(pad, 0))

        self.test_type = tk.StringVar(value="one")
        ttk.Radiobutton(frm_type, text="One-sided (Lower limit only)", variable=self.test_type, value="one", command=self._toggle_limits).pack(side="left", padx=pad, pady=pad)
        ttk.Radiobutton(frm_type, text="Two-sided (Lower & Upper limits)", variable=self.test_type, value="two", command=self._toggle_limits).pack(side="left", padx=pad, pady=pad)

        # Inputs
        frm_inputs = ttk.LabelFrame(self, text="Inputs")
        frm_inputs.pack(fill="both", expand=True, padx=pad, pady=pad)

        ttk.Label(frm_inputs, text="Sample data (comma/space/newline separated):").grid(row=0, column=0, sticky="w", padx=pad, pady=(pad, 0))
        self.txt_samples = tk.Text(frm_inputs, height=8, width=90)
        self.txt_samples.grid(row=1, column=0, columnspan=6, sticky="nsew", padx=pad, pady=(0, pad))
        frm_inputs.rowconfigure(1, weight=1)
        for c in range(6):
            frm_inputs.columnconfigure(c, weight=1)

        ttk.Label(frm_inputs, text="Sample size (n):").grid(row=2, column=0, sticky="w", padx=pad, pady=(pad, 0))
        self.var_n = tk.StringVar(value="- (auto) -")
        ttk.Label(frm_inputs, textvariable=self.var_n).grid(row=2, column=1, sticky="w", padx=(0, pad), pady=(pad, 0))

        ttk.Label(frm_inputs, text="Lower Spec Limit (L):").grid(row=3, column=0, sticky="w", padx=pad, pady=(pad, 0))
        self.ent_L = ttk.Entry(frm_inputs, width=18)
        self.ent_L.grid(row=3, column=1, sticky="w", padx=(0, pad), pady=(pad, 0))

        ttk.Label(frm_inputs, text="Upper Spec Limit (U):").grid(row=3, column=2, sticky="w", padx=pad, pady=(pad, 0))
        self.ent_U = ttk.Entry(frm_inputs, width=18, state="disabled")
        self.ent_U.grid(row=3, column=3, sticky="w", padx=(0, pad), pady=(pad, 0))

        # Buttons
        frm_btn = ttk.Frame(self)
        frm_btn.pack(fill="x", padx=pad, pady=(0, pad))
        ttk.Button(frm_btn, text="Compute PWL", command=self.on_compute).pack(side="left", padx=pad)
        ttk.Button(frm_btn, text="Clear", command=self.on_clear).pack(side="left", padx=pad)

        # Output
        frm_out = ttk.LabelFrame(self, text="Results")
        frm_out.pack(fill="both", expand=False, padx=pad, pady=(0, pad))

        self.var_mean = tk.StringVar()
        self.var_std = tk.StringVar()
        self.var_ql = tk.StringVar()
        self.var_qu = tk.StringVar()
        self.var_pl = tk.StringVar()
        self.var_pu = tk.StringVar()
        self.var_pwl = tk.StringVar()

        row = 0
        ttk.Label(frm_out, text="Mean (X):").grid(row=row, column=0, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_mean).grid(row=row, column=1, sticky="w", padx=(0, pad), pady=4)
        ttk.Label(frm_out, text="Sample Std Dev (Sn):").grid(row=row, column=2, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_std).grid(row=row, column=3, sticky="w", padx=(0, pad), pady=4)

        row += 1
        ttk.Label(frm_out, text="QL:").grid(row=row, column=0, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_ql).grid(row=row, column=1, sticky="w", padx=(0, pad), pady=4)
        ttk.Label(frm_out, text="QU:").grid(row=row, column=2, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_qu).grid(row=row, column=3, sticky="w", padx=(0, pad), pady=4)

        row += 1
        ttk.Label(frm_out, text="PL:").grid(row=row, column=0, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_pl).grid(row=row, column=1, sticky="w", padx=(0, pad), pady=4)
        ttk.Label(frm_out, text="PU:").grid(row=row, column=2, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_pu).grid(row=row, column=3, sticky="w", padx=(0, pad), pady=4)

        row += 1
        ttk.Label(frm_out, text="PWL:").grid(row=row, column=0, sticky="w", padx=pad, pady=4)
        ttk.Label(frm_out, textvariable=self.var_pwl, font=("TkDefaultFont", 12, "bold")).grid(row=row, column=1, sticky="w", padx=(0, pad), pady=4)

        ttk.Label(self, text=APP_FOOTNOTE, foreground="gray").pack(fill="x", padx=pad, pady=(0, pad))

        self._toggle_limits()

    def _toggle_limits(self):
        self.ent_U.configure(state="normal" if self.test_type.get() == "two" else "disabled")

    def _load_default_table(self):
        try:
            self.table = load_table(self.table_path)
        except Exception as e:
            messagebox.showwarning("Table Load", f"Failed to load default table at '{self.table_path}'.\n{e}")

    def on_browse(self):
        path = filedialog.askopenfilename(
            title="Select pwl_table.json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialdir=os.getcwd()
        )
        if path:
            self.var_table_path.set(path)

    def on_reload(self):
        try:
            self.table_path = self.var_table_path.get().strip()
            self.table = load_table(self.table_path)
            messagebox.showinfo("Table Load", f"Loaded Table 1 from:\n{self.table_path}")
        except Exception as e:
            messagebox.showerror("Table Load Error", str(e))

    def on_clear(self):
        self.txt_samples.delete("1.0", tk.END)
        self.ent_L.delete(0, tk.END)
        self.ent_U.delete(0, tk.END)
        for v in (self.var_mean, self.var_std, self.var_ql, self.var_qu, self.var_pl, self.var_pu, self.var_pwl, self.var_n):
            v.set("")

    def _fmt(self, x):
        if x is None:
            return "-"
        if isinstance(x, float):
            if math.isinf(x):
                return "∞" if x > 0 else "-∞"
            return f"{x:.4f}"
        return str(x)

    def on_compute(self):
        try:
            samples = parse_samples(self.txt_samples.get("1.0", tk.END))
            n = len(samples)
            self.var_n.set(str(n))
            if self.table is None:
                raise RuntimeError("Table not loaded. Click 'Reload' after selecting pwl_table.json.")
            L_text = self.ent_L.get().strip()
            if not L_text:
                raise ValueError("Lower Spec Limit (L) is required.")
            L = float(L_text)

            mu, s = mean_and_sample_std(samples)

            if s == 0.0:
                ql = float('inf') if mu >= L else float('-inf')
            else:
                ql = (mu - L) / s
            pl = table_lookup(ql, n, self.table)

            if self.test_type.get() == "one":
                qu = None
                pu = None
                pwl = pl
            else:
                U_text = self.ent_U.get().strip()
                if not U_text:
                    raise ValueError("Upper Spec Limit (U) is required for two-sided test.")
                U = float(U_text)
                if U <= L:
                    raise ValueError("U must be greater than L.")
                if s == 0.0:
                    qu = float('inf') if mu <= U else float('-inf')
                else:
                    qu = (U - mu) / s
                pu = table_lookup(qu, n, self.table)
                pwl = max(0, min(100, pl + pu - 100))

            self.var_mean.set(self._fmt(mu))
            self.var_std.set(self._fmt(s))
            self.var_ql.set(self._fmt(ql))
            self.var_qu.set(self._fmt(qu))
            self.var_pl.set(f"{pl}" if pl is not None else "-")
            self.var_pu.set(f"{pu}" if pu is not None else "-")
            self.var_pwl.set(f"{pwl}")

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    app = PWLApp()
    app.mainloop()
