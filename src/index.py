"""obox Matplotlib Examples Extension (Python 3.14t native .pyd / .so).

Invokes `obox.python.matplotlib.render_png(...)` which delegates directly to `obox_py.pyd`
via Python's C-API extension module interface.
"""
from __future__ import annotations

import os
from typing import Any

if not os.environ.get("MPLCONFIGDIR"):
    try:
        _mpl_cache = os.path.join(os.path.expanduser("~"), ".obox", "mpl-cache")
        os.makedirs(_mpl_cache, exist_ok=True)
        os.environ["MPLCONFIGDIR"] = _mpl_cache
    except Exception:
        pass

CHARTS: list[dict[str, str]] = [
    {
        "id": "waveform",
        "titleZh": "阻尼振荡与 FFT 频谱",
        "titleEn": "Damped Wave & FFT Spectrum",
        "category": "Signal",
        "descZh": "时域阻尼正弦波包络与快速傅里叶频谱双联图",
        "descEn": "Time-domain damped sinusoid envelope paired with FFT magnitude spectrum"
    },
    {
        "id": "grouped_bar",
        "titleZh": "多季度性能分组柱状图",
        "titleEn": "Quarterly Grouped Bar",
        "category": "Comparison",
        "descZh": "多指标分组柱状对比、数值标注与目标基准线",
        "descEn": "Multi-series grouped bar comparison with value labels and target line"
    },
    {
        "id": "scatter_bubble",
        "titleZh": "多簇气泡散点与回归",
        "titleEn": "Cluster Scatter & Regression",
        "category": "Correlation",
        "descZh": "四簇高斯分布散点、气泡权重映射与线性回归拟合",
        "descEn": "Four-cluster scatter with bubble sizing, colormap colorbar & OLS fit"
    },
    {
        "id": "heatmap_contour",
        "titleZh": "二维高斯场热力与等高线",
        "titleEn": "2D Heatmap & Contours",
        "category": "Field",
        "descZh": "解析标量场热力着色叠加等值线标签与色条",
        "descEn": "Analytical 2D scalar field rendered with imshow, contour isolines & colorbar"
    },
    {
        "id": "surface_3d",
        "titleZh": "三维 Sinc 波面曲面图",
        "titleEn": "3D Sinc Wave Surface",
        "category": "3D",
        "descZh": "mplot3d 三维曲面网格、投影等高线与视角控制",
        "descEn": "3D parametric sinc wave surface with projected contours and elevation control"
    },
    {
        "id": "histogram_kde",
        "titleZh": "双峰分布直方图与密度",
        "titleEn": "Bimodal Histogram & PDF",
        "category": "Distribution",
        "descZh": "混合正态直方图叠加理论概率密度曲线与均值标注",
        "descEn": "Gaussian mixture histogram overlaid with analytical density curve & mean markers"
    },
    {
        "id": "donut_radar",
        "titleZh": "环形占比与雷达能力图",
        "titleEn": "Donut & Radar Profile",
        "category": "Composition",
        "descZh": "左图资源占比环形图 + 右图极坐标多维雷达对比",
        "descEn": "Dual subplot pairing a donut allocation ring with a polar radar spider chart"
    },
    {
        "id": "dashboard",
        "titleZh": "四联遥测综合仪表盘",
        "titleEn": "4-Panel Telemetry Dashboard",
        "category": "Dashboard",
        "descZh": "2x2 组合子图：吞吐曲线、延迟箱线、堆叠面积与错误分布",
        "descEn": "2x2 multi-subplot dashboard combining line, boxplot, stacked area & bar charts"
    }
]

ALLOWED_CMAPS = {"viridis", "plasma", "inferno", "coolwarm", "cividis", "turbo"}

_ACTIVE_OBOX: Any = None


def _clamp(val: Any, lo: float, hi: float, default: float) -> float:
    try:
        n = float(val)
    except Exception:
        return default
    if n != n:
        return default
    return max(lo, min(hi, n))


def _safe_cmap(raw: Any) -> str:
    s = str(raw or "viridis").strip()
    return s if s in ALLOWED_CMAPS else "viridis"

def _sanitize_color(raw: Any, fallback: str) -> str:
    if raw is None:
        return fallback
    s = str(raw).strip()
    if not s:
        return fallback
    low = s.lower()
    if low in ("transparent", "none"):
        return fallback
    if low.startswith("rgb(") or low.startswith("rgba("):
        try:
            inner = s[s.index("(") + 1 : s.rindex(")")]
            parts = [p.strip() for p in inner.split(",")]
            if len(parts) >= 3:
                r = max(0, min(255, int(round(float(parts[0])))))
                g = max(0, min(255, int(round(float(parts[1])))))
                b = max(0, min(255, int(round(float(parts[2])))))
                return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return fallback
    if s.startswith("#") and len(s) in (4, 5, 7, 9):
        return s
    return fallback


def _sanitize_theme(theme: Any) -> dict[str, Any]:
    if not isinstance(theme, dict) or theme.get("classic"):
        return {"classic": True}
    dark = bool(theme.get("dark", True))
    return {
        "dark": dark,
        "bg": _sanitize_color(theme.get("bg"), "#0f131a" if dark else "#f8fafc"),
        "surface": _sanitize_color(theme.get("surface"), "#161c26" if dark else "#ffffff"),
        "text": _sanitize_color(theme.get("text"), "#e6edf7" if dark else "#0f172a"),
        "muted": _sanitize_color(theme.get("muted"), "#8b9bb4" if dark else "#64748b"),
        "border": _sanitize_color(theme.get("border"), "#2a3446" if dark else "#dbe3ef"),
        "accent": _sanitize_color(theme.get("accent"), "#a78bfa"),
    }



def build_matplotlib_script(opts: dict[str, Any] | None = None) -> str:
    options = opts if isinstance(opts, dict) else {}
    chart_id = str(options.get("chartId") or "waveform")
    param_a = _clamp(options.get("paramA"), 1.0, 10.0, 3.5)
    param_b = int(round(_clamp(options.get("paramB"), 40, 400, 180)))
    cmap = _safe_cmap(options.get("cmap"))

    if chart_id == "grouped_bar":
        return f"""import numpy as np
import matplotlib.pyplot as plt

quarters = ['Q1', 'Q2', 'Q3', 'Q4']
scale = {param_a:.2f} / 3.5
x = np.arange(len(quarters))
w = 0.25
node_ms = np.array([42, 38, 31, 26]) * scale
py_ms = np.array([35, 31, 27, 22]) * scale
rust_ms = np.array([18, 15, 13, 11]) * scale

fig, ax = plt.subplots(figsize=(8.4, 5.0), layout='constrained')
b1 = ax.bar(x - w, node_ms, w, label='Node Bridge', color='#38bdf8')
b2 = ax.bar(x, py_ms, w, label='Python .pyd', color='#a78bfa')
b3 = ax.bar(x + w, rust_ms, w, label='Rust cdylib', color='#34d399')
for bars in (b1, b2, b3):
    ax.bar_label(bars, fmt='%.1f', padding=3, fontsize=8)
ax.axhline(25 * scale, linestyle='--', linewidth=1.2, color='#f59e0b', label='SLA Target')
ax.set_xticks(x, quarters)
ax.set_ylabel('Render Latency (ms)')
ax.set_title('Quarterly Render Performance by SDK Runtime (Python .pyd)')
ax.grid(True, axis='y', alpha=0.35)
ax.legend(frameon=True)
plt.show()
"""

    if chart_id == "scatter_bubble":
        return f"""import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = {param_b}
spread = 0.35 + {param_a:.2f} * 0.08
centers = [(-2.2, -1.4), (1.8, -1.2), (-1.2, 2.0), (2.4, 2.2)]
xs, ys, cs, ss = [], [], [], []
for idx, (cx, cy) in enumerate(centers):
    k = max(10, n // 4)
    x = rng.normal(cx, spread, k)
    y = rng.normal(cy, spread, k) + 0.35 * (x - cx)
    xs.append(x); ys.append(y)
    cs.append(np.full(k, idx) + rng.uniform(-0.2, 0.2, k))
    ss.append(rng.uniform(28, 220, k))

x_all = np.concatenate(xs); y_all = np.concatenate(ys)
c_all = np.concatenate(cs); s_all = np.concatenate(ss)
slope, intercept = np.polyfit(x_all, y_all, 1)
lx = np.linspace(x_all.min(), x_all.max(), 100)

fig, ax = plt.subplots(figsize=(8.4, 5.2), layout='constrained')
sc = ax.scatter(x_all, y_all, c=c_all, s=s_all, cmap='{cmap}', alpha=0.78, edgecolors='white', linewidths=0.5)
ax.plot(lx, slope * lx + intercept, '--', color='#f97316', linewidth=1.8, label=f'OLS Fit: y={{slope:.2f}}x+{{intercept:.2f}}')
fig.colorbar(sc, ax=ax, label='Cluster Index')
ax.set_title(f'Multi-Cluster Bubble Scatter (N={{len(x_all)}}, Python .pyd)')
ax.set_xlabel('Feature X'); ax.set_ylabel('Feature Y')
ax.grid(True, alpha=0.3); ax.legend()
plt.show()
"""

    if chart_id == "heatmap_contour":
        return f"""import numpy as np
import matplotlib.pyplot as plt

grid_n = min(220, max(60, {param_b}))
freq = {param_a:.2f} * 0.55
x = np.linspace(-3.0, 3.0, grid_n)
y = np.linspace(-3.0, 3.0, grid_n)
X, Y = np.meshgrid(x, y)
Z = np.exp(-0.35 * (X**2 + Y**2)) * np.cos(freq * np.sqrt(X**2 + Y**2)) + 0.45 * np.exp(-((X - 1.3)**2 + (Y + 1.1)**2))

fig, ax = plt.subplots(figsize=(8.2, 5.4), layout='constrained')
im = ax.imshow(Z, extent=[-3, 3, -3, 3], origin='lower', cmap='{cmap}', aspect='auto')
cs = ax.contour(X, Y, Z, levels=9, colors='white', linewidths=0.7, alpha=0.72)
ax.clabel(cs, inline=True, fontsize=8, fmt='%.2f')
fig.colorbar(im, ax=ax, label='Field Amplitude')
ax.set_title(f'2D Analytical Field Heatmap & Isolines (Python .pyd)')
ax.set_xlabel('X Coordinate'); ax.set_ylabel('Y Coordinate')
plt.show()
"""

    if chart_id == "surface_3d":
        return f"""import numpy as np
import matplotlib.pyplot as plt

n = min(110, max(35, {param_b} // 2))
k = {param_a:.2f} * 0.75
u = np.linspace(-4.5, 4.5, n)
X, Y = np.meshgrid(u, u)
R = np.sqrt(X**2 + Y**2) + 1e-9
Z = np.sin(k * R) / R

fig = plt.figure(figsize=(8.4, 5.6), layout='constrained')
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(X, Y, Z, cmap='{cmap}', linewidth=0, antialiased=True, alpha=0.92)
ax.contour(X, Y, Z, zdir='z', offset=-0.45, cmap='{cmap}', linewidths=0.8)
ax.set_zlim(-0.45, 1.05)
ax.view_init(elev=28, azim=35 + {param_a:.2f} * 8)
fig.colorbar(surf, ax=ax, shrink=0.68, pad=0.08, label='sinc(k·r)')
ax.set_title('3D Sinc Wave Surface (Python index.pyd -> obox_py.pyd)')
ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
plt.show()
"""

    if chart_id == "histogram_kde":
        return f"""import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = {param_b} * 5
sep = 1.0 + {param_a:.2f} * 0.28
s1 = rng.normal(-sep, 0.85, n // 2)
s2 = rng.normal(sep, 1.05, n - n // 2)
data = np.concatenate([s1, s2])
grid = np.linspace(data.min() - 1.0, data.max() + 1.0, 300)
pdf = 0.5 * (np.exp(-0.5 * ((grid + sep) / 0.85)**2) / (0.85 * np.sqrt(2 * np.pi))) + \
      0.5 * (np.exp(-0.5 * ((grid - sep) / 1.05)**2) / (1.05 * np.sqrt(2 * np.pi)))

fig, ax = plt.subplots(figsize=(8.4, 5.0), layout='constrained')
ax.hist(data, bins=38, density=True, alpha=0.58, color='#a78bfa', edgecolor='white', linewidth=0.4, label='Observed Samples')
ax.plot(grid, pdf, color='#f97316', linewidth=2.3, label='Analytical Mixture PDF')
ax.axvline(np.mean(data), color='#22c55e', linestyle='--', linewidth=1.4, label=f'Mean = {{np.mean(data):.2f}}')
ax.axvline(np.median(data), color='#38bdf8', linestyle=':', linewidth=1.6, label=f'Median = {{np.median(data):.2f}}')
ax.set_title(f'Bimodal Distribution & Density Curve (N={{n}}, Python .pyd)')
ax.set_xlabel('Value'); ax.set_ylabel('Probability Density')
ax.grid(True, alpha=0.3); ax.legend()
plt.show()
"""

    if chart_id == "donut_radar":
        return f"""import numpy as np
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(9.0, 4.8), layout='constrained')
ax1 = fig.add_subplot(121)
labels = ['Renderer', 'Python .pyd', 'Rust NAPI', 'SQLite', 'Assets']
sizes = [32, 24 + {param_a:.2f}, 18, 14, 12]
colors = ['#a78bfa', '#38bdf8', '#34d399', '#fbbf24', '#fb7185']
ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.0f%%', startangle=120, pctdistance=0.78,
        wedgeprops=dict(width=0.42, edgecolor='none'))
ax1.set_title('Memory Budget Allocation')

ax2 = fig.add_subplot(122, polar=True)
metrics = ['Speed', 'Memory', 'Charts', 'Safety', 'Interop', 'Portability']
angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
angles += angles[:1]
v1 = [9.0, 9.3, 9.7, 8.9, 9.6, 9.2]; v1 += v1[:1]
v2 = [7.4, 7.0, 8.9, 8.2, 8.0, 9.3]; v2 += v2[:1]
ax2.plot(angles, v1, linewidth=2, color='#a78bfa', label='Python .pyd SDK')
ax2.fill(angles, v1, alpha=0.22, color='#a78bfa')
ax2.plot(angles, v2, linewidth=1.8, color='#fb7185', linestyle='--', label='Baseline')
ax2.fill(angles, v2, alpha=0.14, color='#fb7185')
ax2.set_xticks(angles[:-1], metrics)
ax2.set_ylim(0, 10)
ax2.set_title('SDK Capability Radar', pad=14)
ax2.legend(loc='upper right', bbox_to_anchor=(1.25, 1.12), fontsize=8)
plt.show()
"""

    if chart_id == "dashboard":
        return f"""import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(12)
t = np.linspace(0, 24, {param_b})
freq = {param_a:.2f} * 0.4

fig, axes = plt.subplots(2, 2, figsize=(9.2, 5.8), layout='constrained')
axes[0, 0].plot(t, 60 + 18 * np.sin(freq * t) + rng.normal(0, 2.5, len(t)), color='#a78bfa', linewidth=1.6)
axes[0, 0].set_title('Throughput (req/s)'); axes[0, 0].grid(True, alpha=0.3)

lat_groups = [rng.lognormal(2.2, 0.35, 80) for _ in range(4)]
axes[0, 1].boxplot(lat_groups, tick_labels=['US', 'EU', 'AP', 'CN'], patch_artist=True,
                   boxprops=dict(facecolor='#a78bfa', alpha=0.6))
axes[0, 1].set_title('Latency Distribution (ms)'); axes[0, 1].grid(True, axis='y', alpha=0.3)

s_cpu = 22 + 8 * np.sin(t * 0.5)
s_mem = 18 + 5 * np.cos(t * 0.4)
s_io = 10 + 4 * np.sin(t * 0.8 + 1)
axes[1, 0].stackplot(t, s_cpu, s_mem, s_io, labels=['CPU', 'RAM', 'I/O'], colors=['#a78bfa', '#38bdf8', '#fbbf24'], alpha=0.78)
axes[1, 0].set_title('Resource Footprint'); axes[1, 0].legend(loc='upper left', fontsize=8); axes[1, 0].grid(True, alpha=0.3)

codes = ['200', '204', '304', '400', '404', '500']
counts = [840, 210, 165, 34, 22, 6]
axes[1, 1].barh(codes, counts, color=['#22c55e', '#38bdf8', '#a78bfa', '#f59e0b', '#fb7185', '#ef4444'])
axes[1, 1].set_title('HTTP Status Breakdown'); axes[1, 1].grid(True, axis='x', alpha=0.3)

fig.suptitle('obox Telemetry Multi-Subplot Dashboard (Python .pyd)', fontsize=12, fontweight='bold')
plt.show()
"""

    return f"""import numpy as np
import matplotlib.pyplot as plt

n = max(120, {param_b} * 3)
freq = {param_a:.2f}
t = np.linspace(0.0, 2.5, n)
env = np.exp(-0.95 * t)
signal = env * np.sin(2.0 * np.pi * freq * t) + 0.28 * env * np.cos(2.0 * np.pi * (freq * 2.15) * t)

fft_freqs = np.fft.rfftfreq(n, d=(t[1] - t[0]))
fft_mag = np.abs(np.fft.rfft(signal)) / n * 2.0

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.6, 5.4), layout='constrained')
ax1.plot(t, signal, color='#a78bfa', linewidth=1.8, label=f'Signal (f={{freq:.1f}} Hz)')
ax1.plot(t, env, '--', color='#f97316', linewidth=1.1, alpha=0.85, label='Decay Envelope')
ax1.plot(t, -env, '--', color='#f97316', linewidth=1.1, alpha=0.85)
ax1.fill_between(t, signal, 0, color='#a78bfa', alpha=0.14)
ax1.set_title('Damped Harmonic Waveform & FFT Spectrum (Python index.pyd -> obox_py.pyd)')
ax1.set_xlabel('Time (s)'); ax1.set_ylabel('Amplitude')
ax1.grid(True, alpha=0.32); ax1.legend(loc='upper right')

mask = fft_freqs <= max(18.0, freq * 3.5)
ax2.fill_between(fft_freqs[mask], fft_mag[mask], color='#38bdf8', alpha=0.32)
ax2.plot(fft_freqs[mask], fft_mag[mask], color='#38bdf8', linewidth=1.7)
ax2.set_xlabel('Frequency (Hz)'); ax2.set_ylabel('Magnitude')
ax2.grid(True, alpha=0.32)
plt.show()
"""


def activate(context: Any, obox: Any) -> dict[str, Any]:
    global _ACTIVE_OBOX
    _ACTIVE_OBOX = obox

    def _open_app(*_args: Any) -> dict[str, Any]:
        obox.apps.open("matplotlib-examples-py", "window")
        return {"ok": True}

    def _list_charts(*_args: Any) -> list[dict[str, str]]:
        return CHARTS

    def _get_runtime_info(*_args: Any) -> dict[str, Any]:
        info = obox.python.get_runtime_info()
        if isinstance(info, dict):
            out = dict(info)
        else:
            out = {"ready": True}
        out["sdk"] = "python-pyd"
        out["bridge"] = "index.pyd -> obox.python.matplotlib -> obox_py.pyd"
        return out

    def _get_chart_code(opts: Any = None, *_rest: Any) -> dict[str, Any]:
        options = opts if isinstance(opts, dict) else {}
        return {
            "ok": True,
            "chartId": str(options.get("chartId") or "waveform"),
            "code": build_matplotlib_script(options),
        }

    def _render_chart(opts: Any = None, *_rest: Any) -> dict[str, Any]:
        options = opts if isinstance(opts, dict) else {}
        code = build_matplotlib_script(options)
        dpi = int(round(_clamp(options.get("dpi"), 72, 300, 150)))
        theme = _sanitize_theme(options.get("theme"))
        res = obox.python.matplotlib.render_png(code, theme=theme, dpi=dpi)
        out = dict(res) if isinstance(res, dict) else {"ok": False, "error": "Invalid render_png response"}
        out["chartId"] = str(options.get("chartId") or "waveform")
        out["code"] = code
        out["sdk"] = "python-pyd"
        return out

    def _webagg_command(cmd: Any = None, *_rest: Any) -> dict[str, Any]:
        payload = dict(cmd) if isinstance(cmd, dict) else {}
        if "theme" in payload:
            payload["theme"] = _sanitize_theme(payload.get("theme"))
        res = obox.python.matplotlib.webagg_command(payload)
        return dict(res) if isinstance(res, dict) else {"ok": False, "error": "Invalid WebAgg response", "messages": []}

    context.subscriptions.append(obox.commands.register_command("mplExamplesPy.openApp", _open_app))
    context.subscriptions.append(obox.commands.register_command("mplExamplesPy.listCharts", _list_charts))
    context.subscriptions.append(obox.commands.register_command("mplExamplesPy.getRuntimeInfo", _get_runtime_info))
    context.subscriptions.append(obox.commands.register_command("mplExamplesPy.getChartCode", _get_chart_code))
    context.subscriptions.append(obox.commands.register_command("mplExamplesPy.renderChart", _render_chart))
    context.subscriptions.append(obox.commands.register_command("mplExamplesPy.webaggCommand", _webagg_command))
    return {"sdk": "python-pyd", "charts": len(CHARTS)}


def deactivate() -> None:
    global _ACTIVE_OBOX
    if _ACTIVE_OBOX is not None:
        try:
            _ACTIVE_OBOX.python.matplotlib.dispose()
        except Exception:
            pass
    _ACTIVE_OBOX = None
