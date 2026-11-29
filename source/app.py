import os
import sys
import time
import queue
import threading
import subprocess
import json
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from datetime import datetime

try:
    import psutil
except ImportError:
    psutil = None


# ============================================================
# RD OTIMIZACOES - CYBER NEON
# Coloque este arquivo em: source/app.py
# ============================================================

APP_NAME = "RD OTIMIZACOES"
VERSION = "CYBER NEON 4.3 GOLD"

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
LOGS_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"
HISTORY_FILE = LOGS_DIR / "historico.txt"

for folder in (
    SCRIPTS_DIR / "BAT",
    SCRIPTS_DIR / "CMD",
    SCRIPTS_DIR / "REG",
    SCRIPTS_DIR / "EXE",
    SCRIPTS_DIR / "Python",
    LOGS_DIR,
    ASSETS_DIR,
):
    folder.mkdir(parents=True, exist_ok=True)

C = {
    "bg": "#070B14",
    "panel": "#101B2B",
    "panel2": "#14263A",
    "cyan": "#00D9FF",
    "green": "#00F5A0",
    "blue": "#287BFF",
    "red": "#FF426A",
    "yellow": "#FFD166",
    "white": "#EAF6FF",
    "gray": "#849AAF",
    "grid": "#20364D",
}

CATEGORIES = {
    "BAT": ".bat",
    "CMD": ".cmd",
    "PY": ".py",
    "EXE": ".exe",
    "REG": ".reg",
    "TXT": ".txt",
}

work_queue = queue.Queue()
stats_queue = queue.Queue(maxsize=1)
monitor_stop = threading.Event()
cancel_event = threading.Event()
worker_running = False

graph_data = {"CPU": [], "RAM": [], "GPU": []}


def log_to_file(text):
    stamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    try:
        with HISTORY_FILE.open("a", encoding="utf-8") as f:
            f.write(f"[{stamp}] {text}\n")
    except OSError:
        pass


def find_files(extension):
    return sorted(
        p for p in SCRIPTS_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() == extension
    )


def find_all_files():
    files = []
    for extension in CATEGORIES.values():
        files.extend(find_files(extension))
    return sorted(files, key=lambda p: str(p).lower())


def open_path(path):
    try:
        if os.name == "nt":
            os.startfile(str(path))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception as exc:
        messagebox.showerror(APP_NAME, f"Nao foi possivel abrir:\n{exc}")


def detect_gpu():
    """
    Detecta placas NVIDIA, AMD e Intel localmente pelo Windows.
    Uso/temperatura aparecem quando o driver disponibiliza telemetria.
    """
    names = []
    usage = None
    temperature = None

    if os.name == "nt":
        # O Windows identifica o nome do adaptador com qualquer um dos três fabricantes.
        try:
            ps_script = (
                "$ErrorActionPreference='Stop'; "
                "Get-CimInstance Win32_VideoController | "
                "ForEach-Object { $_.Name }"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
                capture_output=True, text=True, timeout=8,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if result.returncode == 0:
                names = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        except Exception:
            pass

        # NVIDIA: telemetria oficial, se o driver disponibilizar nvidia-smi.
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu,temperature.gpu",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=3,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if result.returncode == 0 and result.stdout.strip():
                fields = result.stdout.strip().splitlines()[0].split(",")
                usage = float(fields[0].strip())
                temperature = float(fields[1].strip())
        except Exception:
            pass

        # Fallback do Windows para uso da GPU (pode depender do driver/idioma do Windows).
        if usage is None:
            try:
                ps_counter = (
                    "$ErrorActionPreference='Stop'; "
                    "$c=Get-Counter '\\GPU Engine(*)\\Utilization Percentage' -ErrorAction Stop; "
                    "$v=@($c.CounterSamples | ForEach-Object {[double]$_.CookedValue}); "
                    "if($v.Count -gt 0){[math]::Round(($v | Measure-Object -Maximum).Maximum,1)}"
                )
                result = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", ps_counter],
                    capture_output=True, text=True, timeout=5,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                if result.returncode == 0 and result.stdout.strip():
                    usage = max(0.0, min(100.0, float(result.stdout.strip().splitlines()[-1])))
            except Exception:
                pass

        # Sensores AMD/Intel/NVIDIA pelo LibreHardwareMonitor, se estiver aberto.
        # O programa publica os sensores em root\LibreHardwareMonitor.
        if usage is None or temperature is None:
            try:
                ps_lhm = r"""
$ErrorActionPreference = 'Stop'
$sensors = @(Get-CimInstance -Namespace 'root\LibreHardwareMonitor' -ClassName Sensor -ErrorAction Stop)
$gpuSensors = @($sensors | Where-Object {
    $_.Identifier -match '/gpu-' -or $_.Parent -match 'gpu'
})
$loads = @($gpuSensors | Where-Object {
    $_.SensorType -eq 'Load' -and ($_.Name -match 'GPU|Core|D3D|3D') -and $_.Value -ne $null
} | ForEach-Object { [double]$_.Value })
$temps = @($gpuSensors | Where-Object {
    $_.SensorType -eq 'Temperature' -and ($_.Name -match 'GPU Core|GPU') -and $_.Value -ne $null
} | ForEach-Object { [double]$_.Value })
$u = $null; $t = $null
if ($loads.Count -gt 0) { $u = [math]::Round(($loads | Measure-Object -Maximum).Maximum, 1) }
if ($temps.Count -gt 0) { $t = [math]::Round(($temps | Measure-Object -Minimum).Minimum, 1) }
[pscustomobject]@{ usage = $u; temperature = $t } | ConvertTo-Json -Compress
"""
                result = subprocess.run(
                    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_lhm],
                    capture_output=True, text=True, timeout=7,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                if result.returncode == 0 and result.stdout.strip():
                    sensor_data = json.loads(result.stdout.strip().splitlines()[-1])
                    if usage is None and sensor_data.get("usage") is not None:
                        usage = max(0.0, min(100.0, float(sensor_data["usage"])))
                    if temperature is None and sensor_data.get("temperature") is not None:
                        temperature = float(sensor_data["temperature"])
            except Exception:
                # LHM ausente/fechado ou sensor não publicado: mantém N/D.
                pass

    unique_names = list(dict.fromkeys(names))
    model = " / ".join(unique_names) if unique_names else "GPU não identificada"
    return model, usage, temperature


def cpu_temperature():
    if psutil is None:
        return None
    try:
        sensors = psutil.sensors_temperatures()
        for group in sensors.values():
            for sensor in group:
                if sensor.current is not None:
                    return float(sensor.current)
    except Exception:
        pass
    return None


def collect_stats(gpu_info=None):
    if psutil is None:
        return None
    memory = psutil.virtual_memory()
    root = Path.home().anchor or os.path.abspath(os.sep)
    disk = psutil.disk_usage(root)
    gpu_model, gpu, gpu_temp = gpu_info or ("Consultando...", None, None)
    return {
        "gpu_model": gpu_model,
        "cpu": psutil.cpu_percent(interval=None),
        "ram": memory.percent,
        "ram_used": memory.used / (1024 ** 3),
        "ram_total": memory.total / (1024 ** 3),
        "disk": disk.percent,
        "gpu": gpu,
        "gpu_temp": gpu_temp,
        "cpu_temp": cpu_temperature(),
    }


def monitor_loop():
    """Coleta métricas fora da thread da interface para evitar travamentos."""
    gpu_info = ("Identificando NVIDIA / AMD / Intel...", None, None)
    last_gpu_check = 0.0
    while not monitor_stop.is_set():
        now = time.monotonic()
        if now - last_gpu_check >= 30:
            try:
                gpu_info = detect_gpu()
            except Exception:
                gpu_info = ("GPU não identificada", None, None)
            last_gpu_check = now
        try:
            stats = collect_stats(gpu_info)
            if stats is not None:
                try:
                    stats_queue.get_nowait()
                except queue.Empty:
                    pass
                stats_queue.put_nowait(stats)
        except Exception:
            pass
        monitor_stop.wait(2.5)


def oem_encoding():
    """Pagina de codigos que o cmd.exe usa para escrever acentos."""
    if os.name == "nt":
        try:
            import ctypes
            return f"cp{ctypes.windll.kernel32.GetOEMCP()}"
        except Exception:
            pass
    return "utf-8"


def short_text(text, max_lines=12, max_chars=1500):
    """Guarda so o final da saida, para o log nao crescer sem limite."""
    lines = [line.rstrip() for line in (text or "").splitlines() if line.strip()]
    if len(lines) > max_lines:
        skipped = len(lines) - max_lines
        lines = [f"... ({skipped} linhas anteriores omitidas)"] + lines[-max_lines:]
    result = "\n".join(lines)
    if len(result) > max_chars:
        result = "..." + result[-max_chars:]
    return result


def run_process(command, path, timeout, encoding, env=None):
    no_window = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        return subprocess.run(
            command,
            cwd=str(path.parent),
            stdin=subprocess.DEVNULL,  # pause / set /p / input() nao travam o app
            capture_output=True,
            text=True,
            encoding=encoding,
            errors="replace",
            timeout=timeout,
            env=env,
            creationflags=no_window,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Tempo limite de {timeout} s excedido.")


def check_result(result, ok_message="Concluido."):
    if result.returncode != 0:
        detail = short_text(result.stderr) or short_text(result.stdout)
        raise RuntimeError(
            f"{detail}\n(codigo de saida: {result.returncode})".strip()
        )
    return short_text(result.stdout) or ok_message


def run_one_file(path):
    ext = path.suffix.lower()

    if ext in (".bat", ".cmd"):
        result = run_process(["cmd.exe", "/c", str(path)], path, 300, oem_encoding())
        return check_result(result)

    if ext == ".py":
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        result = run_process([sys.executable, str(path)], path, 300, "utf-8", env)
        return check_result(result)

    if ext == ".reg":
        result = run_process(["reg.exe", "import", str(path)], path, 60, oem_encoding())
        check_result(result)
        return "Registro importado."

    if ext == ".exe":
        try:
            subprocess.Popen([str(path)], cwd=str(path.parent))
        except OSError as exc:
            if getattr(exc, "winerror", None) == 740:
                raise RuntimeError(
                    "Este programa exige administrador. Abra o RD OTIMIZACOES como administrador."
                )
            raise
        return "Executavel iniciado."

    if ext == ".txt":
        open_path(path)
        return "Arquivo aberto."

    raise RuntimeError("Extensao nao suportada.")


def is_admin():
    if os.name != "nt":
        return True
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin():
    """Pede permissao (UAC) e reabre o app como administrador."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        if getattr(sys, "frozen", False):
            args = ["--elevated"]
        else:
            args = [str(Path(__file__).resolve()), "--elevated"]
        params = subprocess.list2cmdline(args)
        result = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, params, None, 1
        )
        return int(result) > 32
    except Exception:
        return False


class SplashScreen:
    def __init__(self, root, on_finish):
        self.root = root
        self.on_finish = on_finish
        self.window = tk.Toplevel(root)
        self.window.overrideredirect(True)
        self.window.configure(bg=C["bg"])
        self.window.geometry("620x340")
        self.window.resizable(False, False)

        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() - 620) // 2
        y = (self.window.winfo_screenheight() - 340) // 2
        self.window.geometry(f"620x340+{x}+{y}")

        frame = tk.Frame(
            self.window,
            bg=C["panel"],
            highlightbackground=C["cyan"],
            highlightthickness=2,
        )
        frame.pack(fill="both", expand=True, padx=3, pady=3)

        tk.Label(
            frame,
            text="RD",
            bg=C["panel"],
            fg=C["cyan"],
            font=("Segoe UI", 48, "bold"),
        ).pack(pady=(35, 0))

        tk.Label(
            frame,
            text="OTIMIZACOES",
            bg=C["panel"],
            fg=C["white"],
            font=("Segoe UI", 22, "bold"),
        ).pack()

        tk.Label(
            frame,
            text="SYSTEM CONTROL CENTER  |  CYBER NEON",
            bg=C["panel"],
            fg=C["gray"],
            font=("Consolas", 9),
        ).pack(pady=(8, 25))

        self.status = tk.Label(
            frame,
            text="INICIALIZANDO SISTEMA...",
            bg=C["panel"],
            fg=C["green"],
            font=("Consolas", 10, "bold"),
        )
        self.status.pack(pady=(0, 10))

        self.bar = tk.Canvas(
            frame, width=430, height=12,
            bg="#26394D", highlightthickness=0,
        )
        self.bar.pack()

        self.percent = tk.Label(
            frame,
            text="0%",
            bg=C["panel"],
            fg=C["cyan"],
            font=("Consolas", 10, "bold"),
        )
        self.percent.pack(pady=10)

        self.value = 0
        self.animate()

    def animate(self):
        if not self.window.winfo_exists():
            return
        self.value += 4
        if self.value > 100:
            self.value = 100

        self.bar.delete("all")
        width = 430 * self.value / 100
        self.bar.create_rectangle(
            0, 0, width, 12, fill=C["cyan"], outline=""
        )
        self.percent.config(text=f"{self.value}%")

        if self.value < 100:
            self.status.config(
                text="CARREGANDO MODULOS..." if self.value < 65 else "PREPARANDO PAINEL..."
            )
            self.window.after(35, self.animate)
        else:
            self.status.config(text="SISTEMA PRONTO")
            self.window.after(350, self.finish)

    def finish(self):
        try:
            self.window.destroy()
        except tk.TclError:
            pass
        self.root.deiconify()
        self.on_finish()


class RDApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} | {VERSION}")
        self.root.geometry("1100x600")
        self.root.minsize(960, 540)
        self.root.configure(bg=C["bg"])
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.values = {}
        self.bars = {}
        self.cards = []
        self.pulse_state = False
        self.current_file = None

        if psutil is not None:
            psutil.cpu_percent(interval=None)
            threading.Thread(target=monitor_loop, daemon=True).start()

        self.build_ui()
        self.refresh_stats()
        self.poll_queue()
        self.draw_graph()
        self.update_clock()
        self.animate_neon()

    def label(self, parent, text, size=10, color=None, bold=False, **kwargs):
        return tk.Label(
            parent,
            text=text,
            bg=parent.cget("bg"),
            fg=color or C["white"],
            font=("Segoe UI", size, "bold" if bold else "normal"),
            **kwargs,
        )

    def button(self, parent, text, command, color=None):
        accent = color or C["cyan"]
        widget = tk.Button(
            parent, text=text, command=command,
            bg=C["panel2"], fg=accent,
            activebackground=accent, activeforeground=C["bg"],
            relief="flat", bd=0, cursor="hand2",
            font=("Segoe UI", 9, "bold"), padx=10, pady=8,
            highlightthickness=1, highlightbackground="#25445B",
        )
        widget.bind("<Enter>", lambda _event: widget.configure(
            bg="#1B3850", highlightbackground=accent, highlightthickness=2
        ))
        widget.bind("<Leave>", lambda _event: widget.configure(
            bg=C["panel2"], highlightbackground="#25445B", highlightthickness=1
        ))
        return widget

    def build_ui(self):
        header = tk.Frame(self.root, bg=C["bg"])
        header.pack(fill="x", padx=18, pady=(10, 3))

        tk.Label(
            header,
            text="RD // OTIMIZACOES",
            bg=C["bg"],
            fg=C["cyan"],
            font=("Segoe UI", 22, "bold"),
        ).pack(side="left")

        self.clock_label = tk.Label(
            header, text="--:--:--", bg=C["bg"],
            fg=C["green"], font=("Consolas", 15, "bold"),
        )
        self.clock_label.pack(side="right")

        self.label(
            self.root, "SYSTEM CONTROL CENTER  |  CYBER NEON EDITION",
            9, C["gray"],
        ).pack(anchor="w", padx=21, pady=(0, 5))

        cards = tk.Frame(self.root, bg=C["bg"])
        cards.pack(fill="x", padx=14)

        for column, (name, color) in enumerate((
            ("CPU", C["cyan"]),
            ("RAM", C["green"]),
            ("GPU", C["blue"]),
            ("DISCO", C["yellow"]),
        )):
            cards.grid_columnconfigure(column, weight=1)
            card = tk.Frame(
                cards, bg=C["panel"],
                highlightbackground="#263D55", highlightthickness=1,
            )
            card.grid(row=0, column=column, sticky="nsew", padx=4, pady=3)
            self.cards.append((card, color))
            self.label(card, name, 11, color, True).pack(anchor="w", padx=14, pady=(12, 3))
            value = self.label(card, "--%", 23, C["white"], True)
            value.pack(anchor="w", padx=14)
            bar = tk.Canvas(card, height=8, bg="#26394D", highlightthickness=0)
            bar.pack(fill="x", padx=14, pady=12)
            self.values[name] = value
            self.bars[name] = bar

        temps = tk.Frame(self.root, bg=C["panel"])
        temps.pack(fill="x", padx=18, pady=5)
        self.cpu_temp_label = self.label(temps, "CPU TEMP: N/D", 10, C["cyan"], True)
        self.cpu_temp_label.pack(side="left", padx=15, pady=12)
        self.gpu_temp_label = self.label(temps, "GPU TEMP: N/D", 10, C["blue"], True)
        self.gpu_temp_label.pack(side="left", padx=15)
        self.gpu_model_label = self.label(
            self.root, "GPU: identificando NVIDIA / AMD / Intel...",
            9, C["gray"], True,
        )
        self.gpu_model_label.pack(anchor="w", padx=24, pady=(0, 2))
        self.system_status = self.label(temps, "SISTEMA ONLINE", 10, C["green"], True)
        self.system_status.pack(side="right", padx=15)

        body = tk.Frame(self.root, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=17, pady=3)

        left = tk.Frame(
            body, bg=C["panel"],
            highlightbackground="#263D55", highlightthickness=1,
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 9))

        right = tk.Frame(
            body, bg=C["panel"], width=340,
            highlightbackground="#263D55", highlightthickness=1,
        )
        right.pack(side="right", fill="y", padx=(9, 0))
        right.pack_propagate(False)

        self.label(left, "MONITORAMENTO EM TEMPO REAL", 12, C["cyan"], True).pack(
            anchor="w", padx=16, pady=15
        )
        self.graph = tk.Canvas(left, height=125, bg="#091321", highlightthickness=0)
        self.graph.pack(fill="x", padx=14)

        self.label(left, "LOG DE ATIVIDADES", 11, C["green"], True).pack(
            anchor="w", padx=16, pady=(15, 8)
        )
        self.log_box = tk.Text(
            left, bg="#08111D", fg=C["white"],
            insertbackground=C["cyan"], font=("Consolas", 9),
            relief="flat", wrap="word",
        )
        self.log_box.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.log_box.tag_config("success", foreground=C["green"])
        self.log_box.tag_config("error", foreground=C["red"])
        self.log_box.tag_config("info", foreground=C["cyan"])
        self.log_box.tag_config("warning", foreground=C["yellow"])

        self.label(right, "CENTRAL DE EXECUCAO", 12, C["cyan"], True).pack(
            anchor="w", padx=15, pady=16
        )
        self.file_count = self.label(right, "Arquivos encontrados: 0", 9, C["gray"])
        self.file_count.pack(anchor="w", padx=15)

        self.progress_status = self.label(right, "AGUARDANDO", 10, C["green"], True)
        self.progress_status.pack(anchor="w", padx=15, pady=(20, 7))

        self.progress = tk.Canvas(right, height=12, bg="#26394D", highlightthickness=0)
        self.progress.pack(fill="x", padx=15)

        self.current_label = self.label(
            right, "Nenhum arquivo em execucao", 8, C["gray"],
            wraplength=300, justify="left",
        )
        self.current_label.pack(anchor="w", padx=15, pady=12)

        self.button(right, "⚡ EXECUTAR TUDO", self.run_all, C["green"]).pack(
            fill="x", padx=14, pady=5
        )
        self.button(right, "CANCELAR EXECUCAO", self.cancel_run, C["red"]).pack(
            fill="x", padx=14, pady=5
        )

        self.label(right, "EXECUCAO POR CATEGORIA", 9, C["gray"], True).pack(
            anchor="w", padx=15, pady=(20, 8)
        )

        category_frame = tk.Frame(right, bg=C["panel"])
        category_frame.pack(fill="x", padx=10)
        for index, category in enumerate(CATEGORIES):
            tk.Button(
                category_frame,
                text=category,
                command=lambda item=category: self.run_category(item),
                bg=C["panel2"], fg=C["cyan"],
                activebackground=C["cyan"], activeforeground=C["bg"],
                relief="flat", font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            ).grid(
                row=index // 3, column=index % 3,
                sticky="ew", padx=4, pady=4, ipady=8,
            )
        for column in range(3):
            category_frame.grid_columnconfigure(column, weight=1)

        footer = tk.Frame(self.root, bg=C["bg"])
        footer.pack(fill="x", padx=17, pady=5)
        self.label(footer, "RD OTIMIZACOES  |  CYBER NEON", 8, C["gray"]).pack(side="left")
        self.button(footer, "SCRIPTS", lambda: open_path(SCRIPTS_DIR)).pack(side="right", padx=4)
        self.button(footer, "HISTORICO", lambda: open_path(LOGS_DIR)).pack(side="right", padx=4)
        self.button(footer, "IMAGENS", lambda: open_path(ASSETS_DIR)).pack(side="right", padx=4)

    def add_log(self, text, tag="info"):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.log_box.insert("end", f"[{stamp}] {text}\n", tag)
        self.log_box.see("end")

    def set_bar(self, name, value, color):
        canvas = self.bars[name]
        canvas.delete("all")
        width = canvas.winfo_width()
        if width > 1:
            fill_width = width * max(0, min(100, value)) / 100
            canvas.create_rectangle(0, 0, fill_width, 8, fill=color, outline="")

    def refresh_stats(self):
        if not self.root.winfo_exists():
            return
        try:
            stats = stats_queue.get_nowait()
            model_text = stats.get("gpu_model", "GPU não identificada")
            self.gpu_model_label.config(text=f"GPU: {model_text}")
            for name, key, color in (
                ("CPU", "cpu", C["cyan"]),
                ("RAM", "ram", C["green"]),
                ("DISCO", "disk", C["yellow"]),
            ):
                value = stats[key]
                self.values[name].config(text=f"{value:.0f}%")
                self.set_bar(name, value, color)

            if stats["gpu"] is None:
                self.values["GPU"].config(text="N/D")
                self.set_bar("GPU", 0, C["blue"])
            else:
                self.values["GPU"].config(text=f'{stats["gpu"]:.0f}%')
                self.set_bar("GPU", stats["gpu"], C["blue"])

            cpu_t, gpu_t = stats["cpu_temp"], stats["gpu_temp"]
            self.cpu_temp_label.config(
                text=f"CPU TEMP: {cpu_t:.0f} °C" if cpu_t is not None else "CPU TEMP: N/D"
            )
            self.gpu_temp_label.config(
                text=f"GPU TEMP: {gpu_t:.0f} °C" if gpu_t is not None else "GPU TEMP: N/D"
            )
            self.system_status.config(text="SISTEMA ONLINE", fg=C["green"])
            self.push_graph("CPU", stats["cpu"])
            self.push_graph("RAM", stats["ram"])
            if stats["gpu"] is not None:
                self.push_graph("GPU", stats["gpu"])
        except queue.Empty:
            pass
        except Exception as exc:
            self.system_status.config(text="MONITORAMENTO COM FALHA", fg=C["yellow"])
            self.add_log(f"Falha no monitoramento: {exc}", "error")
        self.root.after(2500, self.refresh_stats)

    def push_graph(self, name, value):
        graph_data[name].append(value)
        if len(graph_data[name]) > 70:
            graph_data[name].pop(0)

    def draw_graph(self):
        if not self.graph.winfo_exists():
            return
        canvas = self.graph
        canvas.delete("all")
        width = max(canvas.winfo_width(), 100)
        height = max(canvas.winfo_height(), 100)

        for i in range(1, 5):
            y = height * i / 5
            canvas.create_line(0, y, width, y, fill=C["grid"])

        for name, color in (
            ("CPU", C["cyan"]),
            ("RAM", C["green"]),
            ("GPU", C["blue"]),
        ):
            values = graph_data[name]
            if len(values) < 2:
                continue
            points = []
            for i, value in enumerate(values):
                x = i * width / 69
                y = height - max(0, min(100, value)) * height / 100
                points.extend((x, y))
            canvas.create_line(*points, fill=color, width=2, smooth=True)

        canvas.create_text(
            12, 12, anchor="nw", text="USO DOS COMPONENTES (%)",
            fill=C["gray"], font=("Segoe UI", 8),
        )
        self.root.after(1800, self.draw_graph)

    def animate_neon(self):
        """Efeito neon discreto, sem piscadas rápidas."""
        if not self.root.winfo_exists():
            return
        self.pulse_state = not self.pulse_state
        for card, color in self.cards:
            try:
                card.configure(
                    highlightbackground=(color if self.pulse_state else "#20364D"),
                    highlightthickness=2,
                )
            except tk.TclError:
                pass
        self.root.after(3500, self.animate_neon)

    def update_clock(self):
        self.clock_label.config(text=datetime.now().strftime("%H:%M:%S"))
        self.root.after(1000, self.update_clock)

    def start_batch(self, files):
        global worker_running
        if worker_running:
            messagebox.showwarning(APP_NAME, "Ja existe uma execucao em andamento.")
            return

        if not files:
            messagebox.showinfo(APP_NAME, "Nenhum arquivo encontrado.")
            return

        preview = "\n".join(f"• {p.name}" for p in files[:10])
        if len(files) > 10:
            preview += f"\n... e mais {len(files) - 10} arquivo(s)"

        if not messagebox.askyesno(
            "CONFIRMAR EXECUCAO",
            f"Foram encontrados {len(files)} arquivo(s):\n\n{preview}\n\nDeseja continuar?",
        ):
            return

        reg_files = [p for p in files if p.suffix.lower() == ".reg"]
        if reg_files:
            if not messagebox.askyesno(
                "ATENCAO - REGISTRO DO WINDOWS",
                f"O lote contem {len(reg_files)} arquivo(s) REG.\n"
                "Eles podem alterar configuracoes importantes do Windows.\n"
                "Execute somente arquivos que voce conferiu.\n\n"
                "Deseja importar os REG?",
            ):
                files = [p for p in files if p.suffix.lower() != ".reg"]

        if not files:
            self.add_log("Lote vazio: os arquivos REG foram recusados.", "info")
            return

        worker_running = True
        cancel_event.clear()
        self.file_count.config(text=f"Arquivos no lote: {len(files)}")
        self.progress_status.config(text="EXECUTANDO...", fg=C["cyan"])
        self.update_progress(0, len(files))
        self.add_log(f"Iniciando lote com {len(files)} arquivo(s).", "info")

        threading.Thread(
            target=self.worker,
            args=(list(files),),
            daemon=True,
        ).start()

    def run_all(self):
        self.start_batch(find_all_files())

    def run_category(self, category):
        self.start_batch(find_files(CATEGORIES[category]))

    def cancel_run(self):
        if worker_running:
            cancel_event.set()
            self.progress_status.config(text="CANCELAMENTO SOLICITADO...", fg=C["red"])

    def worker(self, files):
        success = 0
        errors = 0
        for index, path in enumerate(files, start=1):
            if cancel_event.is_set():
                break
            work_queue.put(("current", path.name))
            try:
                output = run_one_file(path)
                success += 1
                log_to_file(f"SUCESSO: {path} | {output}")
                work_queue.put(("log", f"SUCESSO: {path.name}", "success"))
                if output and output not in ("Concluido.", "Executavel iniciado.", "Arquivo aberto.", "Registro importado."):
                    work_queue.put(("log", output[:1200], "info"))
            except Exception as exc:
                errors += 1
                detail = str(exc).strip() or exc.__class__.__name__
                denied = (
                    "permission denied" in detail.lower()
                    or "access is denied" in detail.lower()
                    or "acesso negado" in detail.lower()
                    or getattr(exc, "winerror", None) == 5
                )
                if denied:
                    message = f"ACESSO NEGADO: {path.name} — pulando este arquivo e continuando."
                    log_to_file(f"ACESSO NEGADO: {path} | {detail}")
                    work_queue.put(("log", message, "warning"))
                else:
                    log_to_file(f"ERRO: {path} | {detail}")
                    work_queue.put(("log", f"ERRO: {path.name} | {detail}", "error"))
            work_queue.put(("progress", index, len(files)))

        work_queue.put(("finished", success, errors, cancel_event.is_set()))

    def update_progress(self, current, total):
        canvas = self.progress
        canvas.delete("all")
        width = canvas.winfo_width()
        if width > 1 and total:
            fill = width * current / total
            canvas.create_rectangle(0, 0, fill, 12, fill=C["green"], outline="")
        self.progress_status.config(text=f"PROGRESSO: {current}/{total}")

    def poll_queue(self):
        global worker_running
        try:
            while True:
                item = work_queue.get_nowait()
                kind = item[0]
                if kind == "current":
                    self.current_label.config(text=f"Executando: {item[1]}", fg=C["cyan"])
                elif kind == "log":
                    self.add_log(item[1], item[2])
                elif kind == "progress":
                    self.update_progress(item[1], item[2])
                elif kind == "finished":
                    success, errors, was_cancelled = item[1:]
                    worker_running = False
                    if was_cancelled:
                        status, color = "EXECUCAO CANCELADA", C["yellow"]
                    elif errors:
                        status, color = "CONCLUIDO COM ERROS", C["yellow"]
                    else:
                        status, color = "CONCLUIDO COM SUCESSO", C["green"]
                    self.progress_status.config(text=status, fg=color)
                    self.current_label.config(text="Nenhum arquivo em execucao", fg=C["gray"])
                    summary = f"Finalizado: {success} sucesso(s), {errors} erro(s)."
                    self.add_log(summary, "info")
                    log_to_file(summary)
        except queue.Empty:
            pass
        if self.root.winfo_exists():
            self.root.after(100, self.poll_queue)

    def close(self):
        if worker_running:
            if not messagebox.askyesno(
                APP_NAME,
                "Existe uma execucao em andamento. Deseja fechar o painel?",
            ):
                return
            cancel_event.set()
        monitor_stop.set()
        self.root.destroy()


def main():
    root = tk.Tk()
    root.withdraw()

    def launch_app():
        app = RDApp(root)
        if is_admin():
            log_to_file("RD OTIMIZACOES iniciado como administrador.")
        else:
            app.add_log(
                "Sem permissao de administrador: scripts que alteram o sistema "
                "podem falhar com 'Acesso negado'.",
                "warning",
            )

    SplashScreen(root, launch_app)
    root.mainloop()


if __name__ == "__main__":
    # Os scripts alteram o sistema: pede administrador uma unica vez.
    if os.name == "nt" and "--elevated" not in sys.argv and not is_admin():
        if relaunch_as_admin():
            sys.exit(0)
    try:
        main()
    except Exception as exc:
        try:
            messagebox.showerror(APP_NAME, f"Erro ao iniciar:\n{exc}")
        except Exception:
            print(f"Erro ao iniciar: {exc}")
        raise
