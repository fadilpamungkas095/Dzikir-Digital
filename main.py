
import json
from datetime import datetime
from js import document, window, localStorage, navigator
from pyodide.ffi import create_proxy

ZIKIR_DATA = {
    "subhanallah": {"arab": "سُبْحَانَ اللَّهِ", "latin": "Subhanallah — Maha Suci Allah", "target": 33},
    "alhamdulillah": {"arab": "الْحَمْدُ لِلَّهِ", "latin": "Alhamdulillah — Segala Puji Bagi Allah", "target": 33},
    "allahuakbar": {"arab": "اللَّهُ أَكْبَرُ", "latin": "Allahu Akbar — Allah Maha Besar", "target": 33},
    "istighfar": {"arab": "أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ", "latin": "Astaghfirullahal 'Adzim — Aku Memohon Ampun", "target": 100},
    "shalawat": {"arab": "اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ", "latin": "Allahumma Shalli 'Ala Muhammad", "target": 100},
}

COLOR_THEMES = {
    "emerald": ("#10b981", "#34d399", "#064e3b", "#022c22"),
    "gold": ("#f59e0b", "#fcd34d", "#78350f", "#451a03"),
    "sapphire": ("#0ea5e9", "#38bdf8", "#0c4a6e", "#082f49"),
    "rosegold": ("#f43f5e", "#fda4af", "#881337", "#4c0519"),
    "amethyst": ("#a855f7", "#d8b4fe", "#581c87", "#3b0764"),
}

state = {
    "auth_mode": "login",
    "current_user": None,
    "session_count": 0,
    "total_count": 0,
    "target": 33,
    "shape": "shape-classic",
    "color": "emerald",
    "texture": "tex-glossy",
    "diamonds": 24,
}

def get_users():
    raw = localStorage.getItem("tasbih_py_users")
    return json.loads(raw) if raw else {}

def save_users(users):
    localStorage.setItem("tasbih_py_users", json.dumps(users))

def detect_device_specs():
    ua = str(navigator.userAgent)
    platform = str(navigator.platform) if navigator.platform else "Tidak Diketahui"
    lang = str(navigator.language) if navigator.language else "id-ID"
    screen_res = f"{window.screen.width}x{window.screen.height} px"
    cores = str(getattr(navigator, "hardwareConcurrency", "N/A"))
    os_name = "Windows" if "Win" in ua else "Android" if "Android" in ua else "iOS" if ("iPhone" in ua or "iPad" in ua) else "Linux / Mac"
    return {
        "os": os_name,
        "platform": platform,
        "resolusi_layar": screen_res,
        "cpu_cores": cores,
        "bahasa": lang,
        "user_agent": ua[:85] + "..."
    }

def render_diamonds(count):
    container = document.getElementById("diamond-container")
    container.innerHTML = ""
    count = int(count)
    if count <= 0:
        return
    for i in range(count):
        gem = document.createElement("div")
        gem.className = "diamond-gem"
        ratio = i / count
        if ratio < 0.25:
            x, y = 12 + (ratio / 0.25) * 76, 3
        elif ratio < 0.50:
            x, y = 95, 5 + ((ratio - 0.25) / 0.25) * 88
        elif ratio < 0.75:
            x, y = 88 - ((ratio - 0.50) / 0.25) * 76, 95
        else:
            x, y = 3, 92 - ((ratio - 0.75) / 0.25) * 86
        gem.style.left = f"{x}%"
        gem.style.top = f"{y}%"
        container.appendChild(gem)

def apply_visuals():
    dev = document.getElementById("tasbih-device")
    dev.className = f"tasbih-wrapper {state['shape']} {state['texture']} flex flex-col items-center justify-between p-7 relative"
    p, s, b1, b2 = COLOR_THEMES.get(state["color"], COLOR_THEMES["emerald"])
    root = document.documentElement.style
    root.setProperty("--glow-primary", p)
    root.setProperty("--glow-secondary", s)
    root.setProperty("--body-bg-1", b1)
    root.setProperty("--body-bg-2", b2)
    render_diamonds(state["diamonds"])

def sync_account_storage():
    if state["current_user"]:
        users = get_users()
        uname = state["current_user"]
        if uname in users:
            users[uname]["session_count"] = state["session_count"]
            users[uname]["total_count"] = state["total_count"]
            users[uname]["last_active"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            users[uname]["theme"] = {
                "shape": state["shape"],
                "color": state["color"],
                "texture": state["texture"],
                "diamonds": state["diamonds"]
            }
            save_users(users)
    else:
        localStorage.setItem("tasbih_guest_total", str(state["total_count"]))

def update_ui():
    document.getElementById("counter-display").innerText = f"{state['session_count']:04d}"
    document.getElementById("total-zikir-display").innerText = f"{state['total_count']:,}".replace(",", ".")
    document.getElementById("target-display").innerText = str(state["target"])
    document.getElementById("lap-display").innerText = str(state["session_count"] // state["target"])

    if state["current_user"]:
        users = get_users()
        u = users[state["current_user"]]
        document.getElementById("user-badge").innerText = f"Akun: {u['fullname']} (@{state['current_user']})"
        document.getElementById("btn-open-auth").classList.add("hidden")
        document.getElementById("btn-logout").classList.remove("hidden")
        document.getElementById("btn-open-specs").classList.remove("hidden")
    else:
        document.getElementById("user-badge").innerText = "Mode Tamu (Login untuk simpan data spesifikasi)"
        document.getElementById("btn-open-auth").classList.remove("hidden")
        document.getElementById("btn-logout").classList.add("hidden")
        document.getElementById("btn-open-specs").classList.add("hidden")

def on_click_zikir(event):
    state["session_count"] += 1
    state["total_count"] += 1
    sync_account_storage()
    update_ui()

    dev = document.getElementById("tasbih-device")
    dev.classList.add("pulse-glow")
    gems = document.querySelectorAll(".diamond-gem")
    for g in gems:
        g.classList.add("diamond-sparkle")

    def remove_pulse():
        dev.classList.remove("pulse-glow")
        for g in gems:
            g.classList.remove("diamond-sparkle")

    window.setTimeout(create_proxy(remove_pulse), 220)

def on_reset_session(event):
    state["session_count"] = 0
    sync_account_storage()
    update_ui()

def on_reset_total(event):
    if window.confirm("Yakin ingin mereset Total Zikir Keseluruhan menjadi 0?"):
        state["total_count"] = 0
        state["session_count"] = 0
        sync_account_storage()
        update_ui()

def on_change_zikir(event):
    val = document.getElementById("zikir-select").value
    item = ZIKIR_DATA[val]
    document.getElementById("zikir-arab").innerText = item["arab"]
    document.getElementById("zikir-latin").innerText = item["latin"]
    state["target"] = item["target"]
    update_ui()

def switch_auth_mode(mode):
    state["auth_mode"] = mode
    document.getElementById("auth-msg").innerText = ""
    if mode == "register":
        document.getElementById("auth-title").innerText = "Daftar Akun Baru"
        document.getElementById("field-fullname").classList.remove("hidden")
        document.getElementById("btn-submit-auth").innerText = "Daftar & Masuk"
        document.getElementById("tab-register").className = "py-1.5 text-xs font-semibold rounded-lg bg-indigo-600 text-white"
        document.getElementById("tab-login").className = "py-1.5 text-xs font-semibold rounded-lg text-slate-300"
    else:
        document.getElementById("auth-title").innerText = "Masuk ke Akun Tasbih"
        document.getElementById("field-fullname").classList.add("hidden")
        document.getElementById("btn-submit-auth").innerText = "Masuk Sekarang"
        document.getElementById("tab-login").className = "py-1.5 text-xs font-semibold rounded-lg bg-indigo-600 text-white"
        document.getElementById("tab-register").className = "py-1.5 text-xs font-semibold rounded-lg text-slate-300"

def on_submit_auth(event):
    uname = document.getElementById("input-username").value.strip().lower()
    pwd = document.getElementById("input-password").value.strip()
    fullname = document.getElementById("input-fullname").value.strip()
    msg = document.getElementById("auth-msg")

    if not uname or not pwd:
        msg.innerText = "Username dan password wajib diisi."
        return

    users = get_users()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if state["auth_mode"] == "register":
        if not fullname:
            msg.innerText = "Nama lengkap wajib diisi untuk pendaftaran."
            return
        if uname in users:
            msg.innerText = "Username sudah terdaftar, silakan pilih yang lain."
            return
        users[uname] = {
            "fullname": fullname,
            "password": pwd,
            "created_at": now_str,
            "last_active": now_str,
            "login_count": 1,
            "session_count": 0,
            "total_count": 0,
            "device_specs": detect_device_specs(),
            "theme": {
                "shape": state["shape"],
                "color": state["color"],
                "texture": state["texture"],
                "diamonds": state["diamonds"]
            }
        }
        save_users(users)
        state["current_user"] = uname
        state["session_count"] = 0
        state["total_count"] = 0
    else:
        if uname not in users or users[uname]["password"] != pwd:
            msg.innerText = "Username atau password salah."
            return
        users[uname]["login_count"] = users[uname].get("login_count", 0) + 1
        users[uname]["last_active"] = now_str
        users[uname]["device_specs"] = detect_device_specs()
        save_users(users)

        state["current_user"] = uname
        state["session_count"] = users[uname].get("session_count", 0)
        state["total_count"] = users[uname].get("total_count", 0)
        th = users[uname].get("theme", {})
        state["shape"] = th.get("shape", "shape-classic")
        state["color"] = th.get("color", "emerald")
        state["texture"] = th.get("texture", "tex-glossy")
        state["diamonds"] = th.get("diamonds", 24)
        apply_visuals()

    localStorage.setItem("tasbih_active_user", uname)
    close_modal("modal-auth")
    update_ui()

def on_logout(event):
    state["current_user"] = None
    state["session_count"] = 0
    state["total_count"] = int(localStorage.getItem("tasbih_guest_total") or 0)
    localStorage.removeItem("tasbih_active_user")
    update_ui()

def on_open_specs(event):
    if not state["current_user"]:
        return
    users = get_users()
    u = users[state["current_user"]]
    sp = u.get("device_specs", {})
    th = u.get("theme", {})

    document.getElementById("specs-content").innerHTML = f"""
    <div class="bg-slate-800/80 p-3.5 rounded-xl border border-slate-700 space-y-1.5">
        <p class="text-sky-400 font-bold uppercase tracking-wider text-[11px]">1. Identitas & Statistik Akun</p>
        <p><strong>Nama Lengkap:</strong> {u['fullname']}</p>
        <p><strong>Username:</strong> @{state['current_user']}</p>
        <p><strong>Waktu Daftar:</strong> {u['created_at']}</p>
        <p><strong>Terakhir Aktif:</strong> {u['last_active']}</p>
        <p><strong>Jumlah Login:</strong> {u.get('login_count', 1)} kali</p>
        <p><strong>Total Zikir Tercatat:</strong> <span class="text-emerald-400 font-bold">{u['total_count']} kali</span></p>
    </div>
    <div class="bg-slate-800/80 p-3.5 rounded-xl border border-slate-700 space-y-1.5">
        <p class="text-amber-400 font-bold uppercase tracking-wider text-[11px]">2. Spesifikasi Perangkat Pengguna</p>
        <p><strong>Sistem Operasi:</strong> {sp.get('os', '-')}</p>
        <p><strong>Platform Browser:</strong> {sp.get('platform', '-')}</p>
        <p><strong>Resolusi Layar:</strong> {sp.get('resolusi_layar', '-')}</p>
        <p><strong>Core CPU Terdeteksi:</strong> {sp.get('cpu_cores', '-')} Core</p>
        <p><strong>Bahasa Sistem:</strong> {sp.get('bahasa', '-')}</p>
        <p class="text-[11px] text-slate-400 break-all"><strong>User-Agent:</strong> {sp.get('user_agent', '-')}</p>
    </div>
    <div class="bg-slate-800/80 p-3.5 rounded-xl border border-slate-700 space-y-1.5">
        <p class="text-emerald-400 font-bold uppercase tracking-wider text-[11px]">3. Konfigurasi Fisik Tasbih Aktif</p>
        <p><strong>Bentuk:</strong> {th.get('shape', '-')}</p>
        <p><strong>Tema Cahaya Pinggir:</strong> {th.get('color', '-')}</p>
        <p><strong>Tekstur Bodi:</strong> {th.get('texture', '-')}</p>
        <p><strong>Jumlah Berlian Bezel:</strong> {th.get('diamonds', 0)} Butir</p>
    </div>
    """
    open_modal("modal-specs")

def on_save_theme(event):
    state["shape"] = document.getElementById("opt-shape").value
    state["color"] = document.getElementById("opt-color").value
    state["texture"] = document.getElementById("opt-texture").value
    state["diamonds"] = int(document.getElementById("opt-diamonds").value)
    apply_visuals()
    sync_account_storage()
    close_modal("modal-theme")

def open_modal(modal_id):
    m = document.getElementById(modal_id)
    m.classList.remove("hidden")
    m.classList.add("flex")

def close_modal(modal_id):
    m = document.getElementById(modal_id)
    m.classList.add("hidden")
    m.classList.remove("flex")

document.getElementById("btn-count").addEventListener("click", create_proxy(on_click_zikir))
document.getElementById("btn-reset-session").addEventListener("click", create_proxy(on_reset_session))
document.getElementById("btn-reset-total").addEventListener("click", create_proxy(on_reset_total))
document.getElementById("zikir-select").addEventListener("change", create_proxy(on_change_zikir))

document.getElementById("btn-open-auth").addEventListener("click", create_proxy(lambda e: open_modal("modal-auth")))
document.getElementById("close-auth").addEventListener("click", create_proxy(lambda e: close_modal("modal-auth")))
document.getElementById("tab-login").addEventListener("click", create_proxy(lambda e: switch_auth_mode("login")))
document.getElementById("tab-register").addEventListener("click", create_proxy(lambda e: switch_auth_mode("register")))
document.getElementById("btn-submit-auth").addEventListener("click", create_proxy(on_submit_auth))
document.getElementById("btn-logout").addEventListener("click", create_proxy(on_logout))

document.getElementById("btn-open-specs").addEventListener("click", create_proxy(on_open_specs))
document.getElementById("close-specs").addEventListener("click", create_proxy(lambda e: close_modal("modal-specs")))

document.getElementById("btn-open-theme").addEventListener("click", create_proxy(lambda e: open_modal("modal-theme")))
document.getElementById("close-theme").addEventListener("click", create_proxy(lambda e: close_modal("modal-theme")))
document.getElementById("btn-save-theme").addEventListener("click", create_proxy(on_save_theme))

saved_user = localStorage.getItem("tasbih_active_user")
users_db = get_users()
if saved_user and saved_user in users_db:
    state["current_user"] = saved_user
    state["session_count"] = users_db[saved_user].get("session_count", 0)
    state["total_count"] = users_db[saved_user].get("total_count", 0)
    th = users_db[saved_user].get("theme", {})
    state["shape"] = th.get("shape", "shape-classic")
    state["color"] = th.get("color", "emerald")
    state["texture"] = th.get("texture", "tex-glossy")
    state["diamonds"] = th.get("diamonds", 24)
else:
    state["total_count"] = int(localStorage.getItem("tasbih_guest_total") or 0)

apply_visuals()
update_ui()
      
