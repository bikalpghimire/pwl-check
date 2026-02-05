
import tkinter as tk
from tkinter import ttk, messagebox
import math

APP_TITLE = "PWL Calculator (FAA C-110)"
APP_FOOTNOTE = (
    "Prepared By: \n"
    "Bikalp Ghimire (Contact No.: +9779860477581; Email: bikalp.pumori@gmail.com)"
)

# ---- Embedded Table 1 as CSV (PWL,n=3..n=10; includes negative & positive thresholds) ----
TABLE1_CSV = """PWL,n=3,n=4,n=5,n=6,n=7,n=8,n=9,n=10
99,1.1541,1.47,1.6714,1.8008,1.8888,1.952,1.9994,2.0362
98,1.1524,1.44,1.6016,1.6982,1.7612,1.8053,1.8379,1.863
97,1.1496,1.41,1.5427,1.6181,1.6661,1.6993,1.7235,1.742
96,1.1456,1.38,1.4897,1.5497,1.5871,1.6127,1.6313,1.6454
95,1.1405,1.35,1.4407,1.4887,1.5181,1.5381,1.5525,1.5635
94,1.1342,1.32,1.3946,1.4329,1.4561,1.4717,1.4829,1.4914
93,1.1269,1.29,1.3508,1.381,1.3991,1.4112,1.4199,1.4265
92,1.1184,1.26,1.3088,1.3323,1.3461,1.3554,1.362,1.367
91,1.1089,1.23,1.2683,1.286,1.2964,1.3032,1.3081,1.3118
90,1.0982,1.2,1.229,1.2419,1.2492,1.2541,1.2576,1.2602
89,1.0864,1.17,1.1909,1.1995,1.2043,1.2075,1.2098,1.2115
88,1.0736,1.14,1.1537,1.1587,1.1613,1.163,1.1643,1.1653
87,1.0597,1.11,1.1173,1.1192,1.1199,1.1204,1.1208,1.1212
86,1.0448,1.08,1.0817,1.0808,1.08,1.0794,1.0791,1.0789
85,1.0288,1.05,1.0467,1.0435,1.0413,1.0399,1.0389,1.0382
84,1.0119,1.02,1.0124,1.0071,1.0037,1.0015,1,0.999
83,0.9939,0.99,0.9785,0.9715,0.9671,0.9643,0.9624,0.961
82,0.9749,0.96,0.9452,0.9367,0.9315,0.9281,0.9258,0.9241
81,0.955,0.93,0.9123,0.9025,0.8966,0.8928,0.8901,0.8882
80,0.9342,0.9,0.8799,0.869,0.8625,0.8583,0.8554,0.8533
79,0.9124,0.87,0.8478,0.836,0.8291,0.8245,0.8214,0.8192
78,0.8897,0.84,0.816,0.8036,0.7962,0.7915,0.7882,0.7858
77,0.8662,0.81,0.7846,0.7716,0.764,0.759,0.7556,0.7531
76,0.8417,0.78,0.7535,0.7401,0.7322,0.7271,0.7236,0.7211
75,0.8165,0.75,0.7226,0.7089,0.7009,0.6958,0.6922,0.6896
74,0.7904,0.72,0.6921,0.6781,0.6701,0.6649,0.6613,0.6587
73,0.7636,0.69,0.6617,0.6477,0.6396,0.6344,0.6308,0.6282
72,0.736,0.66,0.6316,0.6176,0.6095,0.6044,0.6008,0.5982
71,0.7077,0.63,0.6016,0.5878,0.5798,0.5747,0.5712,0.5686
70,0.6787,0.6,0.5719,0.5582,0.5504,0.5454,0.5419,0.5394
69,0.649,0.57,0.5423,0.529,0.5213,0.5164,0.513,0.5105
68,0.6187,0.54,0.5129,0.4999,0.4924,0.4877,0.4844,0.482
67,0.5878,0.51,0.4836,0.471,0.4638,0.4592,0.456,0.4537
66,0.5563,0.48,0.4545,0.4424,0.4355,0.431,0.428,0.4257
65,0.5242,0.45,0.4255,0.4139,0.4073,0.403,0.4001,0.398
64,0.4916,0.42,0.3967,0.3856,0.3793,0.3753,0.3725,0.3705
63,0.4586,0.39,0.3679,0.3575,0.3515,0.3477,0.3451,0.3432
62,0.4251,0.36,0.3392,0.3295,0.3239,0.3203,0.3179,0.3161
61,0.3911,0.33,0.3107,0.3016,0.2964,0.2931,0.2908,0.2892
60,0.3568,0.3,0.2822,0.2738,0.2691,0.266,0.2639,0.2624
59,0.3222,0.27,0.2537,0.2461,0.2418,0.2391,0.2372,0.2358
58,0.2872,0.24,0.2254,0.2186,0.2147,0.2122,0.2105,0.2093
57,0.2519,0.21,0.1971,0.1911,0.1877,0.1855,0.184,0.1829
56,0.2164,0.18,0.1688,0.1636,0.1607,0.1588,0.1575,0.1566
55,0.1806,0.15,0.1406,0.1363,0.1338,0.1322,0.1312,0.1304
54,0.1447,0.12,0.1125,0.109,0.107,0.1057,0.1049,0.1042
53,0.1087,0.09,0.0843,0.0817,0.0802,0.0793,0.0786,0.0781
52,0.0725,0.06,0.0562,0.0544,0.0534,0.0528,0.0524,0.0521
51,0.0363,0.03,0.0281,0.0272,0.0267,0.0264,0.0262,0.026
50,0,0,0,0,0,0,0,0
49,-0.0363,-0.03,-0.0281,-0.0272,-0.0267,-0.0264,-0.0262,-0.026
48,-0.0725,-0.06,-0.0562,-0.0544,-0.0534,-0.0528,-0.0524,-0.0521
47,-0.1087,-0.09,-0.0843,-0.0817,-0.0802,-0.0793,-0.0786,-0.0781
46,-0.1447,-0.12,-0.1125,-0.109,-0.107,-0.1057,-0.1049,-0.1042
45,-0.1806,-0.15,-0.1406,-0.1363,-0.1338,-0.1322,-0.1312,-0.1304
44,-0.2164,-0.18,-0.1688,-0.1636,-0.1607,-0.1588,-0.1575,-0.1566
43,-0.2519,-0.21,-0.1971,-0.1911,-0.1877,-0.1855,-0.184,-0.1829
42,-0.2872,-0.24,-0.2254,-0.2186,-0.2147,-0.2122,-0.2105,-0.2093
41,-0.3222,-0.27,-0.2537,-0.2461,-0.2418,-0.2391,-0.2372,-0.2358
40,-0.3568,-0.3,-0.2822,-0.2738,-0.2691,-0.266,-0.2639,-0.2624
39,-0.3911,-0.33,-0.3107,-0.3016,-0.2964,-0.2931,-0.2908,-0.2892
38,-0.4251,-0.36,-0.3392,-0.3295,-0.3239,-0.3203,-0.3179,-0.3161
37,-0.4586,-0.39,-0.3679,-0.3575,-0.3515,-0.3477,-0.3451,-0.3432
36,-0.4916,-0.42,-0.3967,-0.3856,-0.3793,-0.3753,-0.3725,-0.3705
35,-0.5242,-0.45,-0.4255,-0.4139,-0.4073,-0.403,-0.4001,-0.398
34,-0.5563,-0.48,-0.4545,-0.4424,-0.4355,-0.431,-0.428,-0.4257
33,-0.5878,-0.51,-0.4836,-0.471,-0.4638,-0.4592,-0.456,-0.4537
32,-0.6187,-0.54,-0.5129,-0.4999,-0.4924,-0.4877,-0.4844,-0.482
31,-0.649,-0.57,-0.5423,-0.529,-0.5213,-0.5164,-0.513,-0.5105
30,-0.6787,-0.6,-0.5719,-0.5582,-0.5504,-0.5454,-0.5419,-0.5394
29,-0.7077,-0.63,-0.6016,-0.5878,-0.5798,-0.5747,-0.5712,-0.5686
28,-0.736,-0.66,-0.6316,-0.6176,-0.6095,-0.6044,-0.6008,-0.5982
27,-0.7636,-0.69,-0.6617,-0.6477,-0.6396,-0.6344,-0.6308,-0.6282
26,-0.7904,-0.72,-0.6921,-0.6781,-0.6701,-0.6649,-0.6613,-0.6587
25,-0.8165,-0.75,-0.7226,-0.7089,-0.7009,-0.6958,-0.6922,-0.6896
24,-0.8417,-0.78,-0.7535,-0.7401,-0.7322,-0.7271,-0.7236,-0.7211
23,-0.8662,-0.81,-0.7846,-0.7716,-0.764,-0.759,-0.7556,-0.7531
22,-0.8897,-0.84,-0.816,-0.8036,-0.7962,-0.7915,-0.7882,-0.7858
21,-0.9124,-0.87,-0.8478,-0.836,-0.8291,-0.8245,-0.8214,-0.8192
20,-0.9342,-0.9,-0.8799,-0.869,-0.8625,-0.8583,-0.8554,-0.8533
19,-0.955,-0.93,-0.9123,-0.9025,-0.8966,-0.8928,-0.8901,-0.8882
18,-0.9749,-0.96,-0.9452,-0.9367,-0.9315,-0.9281,-0.9258,-0.9241
17,-0.9939,-0.99,-0.9785,-0.9715,-0.9671,-0.9643,-0.9624,-0.961
16,-1.0119,-1.02,-1.0124,-1.0071,-1.0037,-1.0015,-1,-0.999
15,-1.0288,-1.05,-1.0467,-1.0435,-1.0413,-1.0399,-1.0389,-1.0382
14,-1.0448,-1.08,-1.0817,-1.0808,-1.08,-1.0794,-1.0791,-1.0789
13,-1.0597,-1.11,-1.1173,-1.1192,-1.1199,-1.1204,-1.1208,-1.1212
12,-1.0736,-1.14,-1.1537,-1.1587,-1.1613,-1.163,-1.1643,-1.1653
11,-1.0864,-1.17,-1.1909,-1.1995,-1.2043,-1.2075,-1.2098,-1.2115
10,-1.0982,-1.2,-1.229,-1.2419,-1.2492,-1.2541,-1.2576,-1.2602
9,-1.1089,-1.23,-1.2683,-1.286,-1.2964,-1.3032,-1.3081,-1.3118
8,-1.1184,-1.26,-1.3088,-1.3323,-1.3461,-1.3554,-1.362,-1.367
7,-1.1269,-1.29,-1.3508,-1.381,-1.3991,-1.4112,-1.4199,-1.4265
6,-1.1342,-1.32,-1.3946,-1.4329,-1.4561,-1.4717,-1.4829,-1.4914
5,-1.1405,-1.35,-1.4407,-1.4887,-1.5181,-1.5381,-1.5525,-1.5635
4,-1.1456,-1.38,-1.4897,-1.5497,-1.5871,-1.6127,-1.6313,-1.6454
3,-1.1496,-1.41,-1.5427,-1.6181,-1.6661,-1.6993,-1.7235,-1.742
2,-1.1524,-1.44,-1.6016,-1.6982,-1.7612,-1.8053,-1.8379,-1.863
1,-1.1541,-1.47,-1.6714,-1.8008,-1.8888,-1.952,-1.9994,-2.0362
"""

def parse_table1_csv_to_jsonlike(csv_text: str):
    # Minimal CSV parser (no external deps)
    lines = [ln.strip() for ln in csv_text.strip().splitlines() if ln.strip()]
    header = [h.strip() for h in lines[0].split(",")]
    if not header or header[0].lower() != "pwl":
        raise ValueError("First column must be 'PWL'.")

    n_cols = []
    for idx, h in enumerate(header[1:], start=1):
        if not h.lower().startswith("n="):
            continue
        n_val = h.split("=", 1)[1].strip()
        n_cols.append((idx, n_val))

    out = {}
    for ln in lines[1:]:
        parts = [p.strip() for p in ln.split(",")]
        if not parts or parts[0] == "":
            continue
        pwl = int(float(parts[0]))
        for idx, n_val in n_cols:
            if idx >= len(parts):
                continue
            cell = parts[idx]
            if cell == "":
                continue
            q = float(cell)
            out.setdefault(n_val, {"q_to_p": {}})
            out[n_val]["q_to_p"][f"{q:.4f}"] = pwl
    return out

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

def table_lookup(q, n, table):
    """
    Unified lookup using embedded thresholds.
    Rule: return P for the first tabulated Q >= q (enforces 'next higher PWL').
    """
    n_key = str(n)
    if n_key not in table:
        raise ValueError(f"n={n} not supported. Available: {', '.join(sorted(table.keys()))}")
    items = sorted(((float(k), int(v)) for k, v in table[n_key]["q_to_p"].items()), key=lambda x: x[0])
    for q_key, p in items:
        if q_key >= q:
            return p
    return items[-1][1]

class PWLApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("900x720")
        self.table = parse_table1_csv_to_jsonlike(TABLE1_CSV)
        self._build_ui()

    def _build_ui(self):
        pad = 8

        frm_type = ttk.LabelFrame(self, text="Test Type")
        frm_type.pack(fill="x", padx=pad, pady=(pad, 0))

        self.test_type = tk.StringVar(value="one")
        ttk.Radiobutton(frm_type, text="One-sided (Lower limit only)", variable=self.test_type, value="one", command=self._toggle_limits).pack(side="left", padx=pad, pady=pad)
        ttk.Radiobutton(frm_type, text="Two-sided (Lower & Upper limits)", variable=self.test_type, value="two", command=self._toggle_limits).pack(side="left", padx=pad, pady=pad)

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

        frm_btn = ttk.Frame(self)
        frm_btn.pack(fill="x", padx=pad, pady=(0, pad))
        ttk.Button(frm_btn, text="Compute PWL", command=self.on_compute).pack(side="left", padx=pad)
        ttk.Button(frm_btn, text="Clear", command=self.on_clear).pack(side="left", padx=pad)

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
