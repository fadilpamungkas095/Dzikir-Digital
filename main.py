import json
from datetime import datetime
from js import document, window, localStorage, navigator, FileReader, Blob, URL
from pyodide.ffi import create_proxy

OWNER_USERNAMES = ["fadhil", "fadilpamungkas095", "admin"]

ZIKIR_DATA = {
    "subhanallah": {"arab": "سُبْحَانَ اللَّهِ", "latin": "Subhanallah — Maha Suci Allah", "voice": "Subhanallah", "target": 33},
    "alhamdulillah": {"arab": "الْحَمْدُ لِلَّهِ", "latin": "Alhamdulillah — Segala Puji Bagi Allah", "voice": "Alhamdulillah", "target": 33},
    "allahuakbar": {"arab": "اللَّهُ أَكْبَرُ", "latin": "Allahu Akbar — Allah Maha Besar", "voice": "Allahu Akbar", "target": 33},
    "istighfar": {"arab": "أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ", "latin": "Astaghfirullahal 'Adzim", "voice": "Astaghfirullah", "target": 100},
    "shalawat": {"arab": "اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ", "latin": "Allahumma Shalli 'Ala Muhammad", "voice": "Allahumma shalli ala Muhammad", "target": 100},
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
    "zikir_key": "subhanallah",
    "session_count": 0,
    "total_count": 0,
    "target": 33,
    "shape": "shape-classic",
    "color": "emerald",
    "texture": "tex-glossy",
    "diamonds": 24,
    "settings": {
        "custom_target": 33,
        "target_lock": False,
        "sfx_on": True,
        "sfx_type": "water",
        "voice_on": True,
        "vibrate_on": True,
        "bg_preset": "default",
        "bg_color": "#0f172a",
        "bg_image": ""
    }
}

_audio_ctx = None

def play_sfx_py(sfx_type):
    global _audio_ctx
    if _audio_ctx is None:
        AudioCtx = getattr(window, "AudioContext", None) or getattr(window, "webkitAudioContext", None)
        if AudioCtx:
            _audio_ctx = AudioCtx.new()
    if not _audio_ctx:
        return
    if _audio_ctx.state == "suspended":
        _audio_ctx.resume()
    now = _audio_ctx.currentTime
    osc = _audio_ctx.createOscillator()
    gain = _audio_ctx.createGain()
    osc.connect(gain)
    gain.connect(_audio_ctx.destination)
    if sfx_type == "water":
        osc.type = "sine"
        osc.frequency.setValueAtTime(520, now)
        osc.frequency.exponentialRampToValueAtTime(1280, now + 0.14)
        gain.gain.setValueAtTime(0.01, now)
        gain.gain.linearRampToValueAtTime(0.32, now + 0.02)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.22)
        osc.start(now)
        osc.stop(now + 0.23)
    elif sfx_type == "crystal":
        osc.type = "triangle"
        osc.frequency.setValueAtTime(1560, now)
        osc.frequency.exponentialRampToValueAtTime(1180, now + 0.25)
        gain.gain.setValueAtTime(0.25, now)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.35)
        osc.start(now)
        osc.stop(now + 0.36)
    else:
        osc.type = "sine"
        osc.frequency.setValueAtTime(220, now)
        osc.frequency.exponentialRampToValueAtTime(75, now + 0.05)
        gain.gain.setValueAtTime(0.4, now)
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.06)
        osc.start(now)
        osc.stop(now + 0.07)

def trigger_feedback(target_reached=False):
    st = state["settings"]
    if st["sfx_on"]:
        play_sfx_py(st["sfx_type"])
    if st["voice_on"] and hasattr(window, "speechSynthesis"):
        window.speechSynthesis.cancel()
        utter = window.SpeechSynthesisUtterance.new(ZIKIR_DATA[state["zikir_key"]]["voice"])
        utter.lang = "id-ID"
        utter.rate = 1.15
        window.speechSynthesis.speak(utter)
    if st["vibrate_on"] and hasattr(navigator, "vibrate"):
        if target_reached:
            navigator.vibrate([70, 40, 90])
        else:
            navigator.vibrate(28)

def get_users():
    raw = localStorage.getItem("tasbih_py_users")
    return json.loads(raw) if raw else {}

def save_users(users):
    localStorage.setItem("tasbih_py_users", json.dumps(users))

def detect_device_specs():
    ua = str(navigator.userAgent)
    if "Android" in ua:
        os_name = "Android"
    elif "iPhone" in ua or "iPad" in ua:
        os_name = "iOS"
    elif "Win" in ua:
        os_name = "Windows"
    else:
        os_name = "Linux/Mac"
    return {
        "os": os_name,
        "platform": str(navigator.platform or "-"),
        "resolusi_layar": f"{window.screen.width}x{window.screen.height} px",
        "cpu_cores": str(getattr(navigator, "hardwareConcurrency", "-")),
        "bahasa": str(navigator.language or "id-ID"),
        "user_agent": ua[:75] + "..."
    }

def render_diamonds(count):
    container = document.getElementById("diamond-container")
    container.innerHTML = ""
    count = int(count)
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

    body = document.getElementById("app-body").style
    st = state["settings"]
    body.backgroundImage = "none"
    if st["bg_preset"] == "masjid":
        body.background = "radial-gradient(circle at top, #064e3b 0%, #020617 100%)"
    elif st["bg_preset"] == "sky":
        body.background = "radial-gradient(circle at top, #0c4a6e 0%, #020617 100%)"
    elif st["bg_preset"] == "custom-color":
        body.background = st["bg_color"]
    elif st["bg_preset"] == "custom-image" and st["bg_image"]:
        body.backgroundImage = f"url('{st['bg_image']}')"
        body.backgroundSize = "cover"
        body.backgroundPosition = "center"
    else:
        body.background = "radial-gradient(circle at top, #0f172a 0%, #020617 100%)"

def sync_storage():
    localStorage.setItem("tasbih_settings", json.dumps(state["settings"]))
    if state["current_user"]:
        users = get_users()
        u = state["current_user"]
        if u in users:
            users[u]["session_count"] = state["session_count"]
            users[u]["total_count"] = state["total_count"]
            users[u]["target"] = state["target"]
            users[u]["last_active"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            users[u]["theme"] = {
                "shape": state["shape"],
                "color": state["color"],
                "texture": state["texture"],
                "diamonds": state["diamonds"]
            }
            save_users(users)
    else:
        localStorage.setItem("tasbih_guest_total", str(state["total_count"]))

def update_ui():
    t = max(1, int(state["target"]))
    document.getElementById("counter-display").innerText = f"{state['session_count']:04d}"
    document.getElementById("total-zikir-display").innerText = f"{state['total_count']:,}".replace(",", ".")
    document.getElementById("target-display").innerText = str(t)
    document.getElementById("lap-display").innerText = str(state["session_count"] // t)
    btn_specs = document.getElementById("btn-open-specs")
    if state["current_user"]:
        users = get_users()
        u = users[state["current_user"]]
        document.getElementById("user-badge").innerText = f"Akun: {u['fullname']} (@{state['current_user']})"
        document.getElementById("btn-open-auth").classList.add("hidden")
        document.getElementById("btn-logout").classList.remove("hidden")
        if state["current_user"] in OWNER_USERNAMES:
            btn_specs.classList.remove("hidden")
        else:
            btn_specs.classList.add("hidden")
    else:
        document.getElementById("user-badge").innerText = "Mode Tamu"
        document.getElementById("btn-open-auth").classList.remove("hidden")
        document.getElementById("btn-logout").classList.add("hidden")
        btn_specs.classList.add("hidden")

def on_click_zikir(event):
    state["session_count"] += 1
    state["total_count"] += 1
    t = max(1, int(state["target"]))
    reached = (state["session_count"] % t == 0)
    trigger_feedback(reached)
    sync_storage()
    update_ui()
    dev = document.getElementById("tasbih-device")
    dev.classList.add("pulse-glow")
    gems = document.querySelectorAll(".diamond-gem")
    for g in gems:
        g.classList.add("diamond-sparkle")
    def clear_fx():
        dev.classList.remove("pulse-glow")
        for g in gems:
            g.classList.remove("diamond-sparkle")
    window.setTimeout(create_proxy(clear_fx), 350 if reached else 220)

def on_reset_session(event):
    state["session_count"] = 0
    sync_storage()
    update_ui()

def on_reset_total(event):
    if window.confirm("Reset Total Zikir Keseluruhan menjadi 0?"):
        state["total_count"] = 0
        state["session_count"] = 0
        sync_storage()
        update_ui()

def on_change_zikir(event):
    key = document.getElementById("zikir-select").value
    state["zikir_key"] = key
    item = ZIKIR_DATA[key]
    document.getElementById("zikir-arab").innerText = item["arab"]
    document.getElementById("zikir-latin").innerText = item["latin"]
    if not state["settings"].get("target_lock", False):
        state["target"] = item["target"]
        state["settings"]["custom_target"] = item["target"]
    sync_storage()
    update_ui()

def open_modal(mid):
    m = document.getElementById(mid)
    m.classList.remove("hidden")
    m.classList.add("flex")

def close_modal(mid):
    m = document.getElementById(mid)
    m.classList.add("hidden")
    m.classList.remove("flex")

def on_download_backup(event):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user_label = state["current_user"] if state["current_user"] else "Mode Tamu"
    report = (
        f"=== CATATAN ZIKIR TASBIH DIGITAL LUX ===\n"
        f"Waktu Unduh   : {now_str}\n"
        f"Akun Pengguna : {user_label}\n"
        f"Bacaan Aktif  : {ZIKIR_DATA[state['zikir_key']]['latin']}\n"
        f"Target Zikir  : {state['target']}\n"
        f"Hitungan Sesi : {state['session_count']}\n"
        f"Total Zikir   : {state['total_count']}\n"
        f"=========================================\n"
    )
    blob = Blob.new([report], {"type": "text/plain;charset=utf-8"})
    url = URL.createObjectURL(blob)
    a = document.createElement("a")
    a.href = url
    a.download = "catatan-zikir-hp.txt"
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)

def on_open_setting(event):
    st = state["settings"]
    document.getElementById("set-custom-target").value = str(state["target"])
    document.getElementById("set-target-lock").checked = st.get("target_lock", True)
    document.getElementById("set-sfx-on").checked = st["sfx_on"]
    document.getElementById("set-sfx-type").value = st["sfx_type"]
    document.getElementById("set-voice-on").checked = st["voice_on"]
    document.getElementById("set-vibrate-on").checked = st["vibrate_on"]
    document.getElementById("set-bg-preset").value = st["bg_preset"]
    document.getElementById("set-bg-color").value = st["bg_color"]
    open_modal("modal-setting")

def set_preset_target(val):
    document.getElementById("set-custom-target").value = str(val)

def on_bg_file_change(event):
    files = event.target.files
    if files.length > 0:
        reader = FileReader.new()
        def on_load(e):
            state["settings"]["bg_image"] = e.target.result
            state["settings"]["bg_preset"] = "custom-image"
            document.getElementById("set-bg-preset").value = "custom-image"
        reader.onload = create_proxy(on_load)
        reader.readAsDataURL(files.item(0))

def on_save_setting(event):
    st = state["settings"]
    raw_t = document.getElementById("set-custom-target").value.strip()
    try:
        new_target = max(1, int(raw_t))
    except ValueError:
        new_target = 33
    state["target"] = new_target
    st["custom_target"] = new_target
    st["target_lock"] = document.getElementById("set-target-lock").checked
    st["sfx_on"] = document.getElementById("set-sfx-on").checked
    st["sfx_type"] = document.getElementById("set-sfx-type").value
    st["voice_on"] = document.getElementById("set-voice-on").checked
    st["vibrate_on"] = document.getElementById("set-vibrate-on").checked
    st["bg_preset"] = document.getElementById("set-bg-preset").value
    st["bg_color"] = document.getElementById("set-bg-color").value
    apply_visuals()
    sync_storage()
    update_ui()
    close_modal("modal-setting")

def switch_auth_mode(mode):
    state["auth_mode"] = mode
    document.getElementById("auth-msg").innerText = ""
    is_reg = (mode == "register")
    document.getElementById("auth-title").innerText = "Daftar Akun Baru" if is_reg else "Masuk ke Akun Tasbih"
    document.getElementById("btn-submit-auth").innerText = "Daftar & Masuk" if is_reg else "Masuk Sekarang"
    if is_reg:
        document.getElementById("field-fullname").classList.remove("hidden")
    else:
        document.getElementById("field-fullname").classList.add("hidden")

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
            msg.innerText = "Nama lengkap wajib diisi."
            return
        if uname in users:
            msg.innerText = "Username sudah dipakai."
            return
        users[uname] = {
            "fullname": fullname,
            "password": pwd,
            "created_at": now_str,
            "last_active": now_str,
            "login_count": 1,
            "session_count": 0,
            "total_count": 0,
            "target": state["target"],
            "device_specs": detect_device_specs(),
            "theme": {
                "shape": state["shape"],
                "color": state["color"],
                "texture": state["texture"],
                "diamonds": state["diamonds"]
            }
        }
        save_users(users)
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
    state["target"] = users[uname].get("target", state["target"])
    th = users[uname].get("theme", {})
    state["shape"] = th.get("shape", "shape-classic")
    state["color"] = th.get("color", "emerald")
    state["texture"] = th.get("texture", "tex-glossy")
    state["diamonds"] = th.get("diamonds", 24)
    localStorage.setItem("tasbih_active_user", uname)
    apply_visuals()
    close_modal("modal-auth")
    update_ui()

def on_logout(event):
    state["current_user"] = None
    state["session_count"] = 0
    state["total_count"] = int(localStorage.getItem("tasbih_guest_total") or 0)
    localStorage.removeItem("tasbih_active_user")
    update_ui()

def on_open_specs(event):
    if state["current_user"] not in OWNER_USERNAMES:
        return
    users = get_users()
    cards = []
    for uname, u in users.items():
        sp = u.get("device_specs", {})
        cards.append(f"""
        <div class="bg-slate-800/85 p-3.5 rounded-xl border border-slate-700 space-y-1">
            <p class="text-amber-400 font-bold">{u['fullname']} (@{uname})</p>
            <p>Total Zikir: <strong class="text-emerald-400">{u['total_count']}x</strong> | Target: {u.get('target', 33)} | Login: {u.get('login_count', 1)}x</p>
            <p>Perangkat: {sp.get('os', '-')} ({sp.get('resolusi_layar', '-')}, {sp.get('cpu_cores', '-')} Core)</p>
            <p class="text-[11px] text-slate-400">Aktif Terakhir: {u['last_active']}</p>
        </div>""")
    document.getElementById("specs-content").innerHTML = "".join(cards) if cards else "<p>Belum ada data akun.</p>"
    open_modal("modal-specs")

def on_save_theme(event):
    state["shape"] = document.getElementById("opt-shape").value
    state["color"] = document.getElementById("opt-color").value
    state["texture"] = document.getElementById("opt-texture").value
    state["diamonds"] = int(document.getElementById("opt-diamonds").value)
    apply_visuals()
    sync_storage()
    close_modal("modal-theme")

document.getElementById("btn-count").addEventListener("click", create_proxy(on_click_zikir))
document.getElementById("btn-reset-session").addEventListener("click", create_proxy(on_reset_session))
document.getElementById("btn-reset-total").addEventListener("click", create_proxy(on_reset_total))
document.getElementById("zikir-select").addEventListener("change", create_proxy(on_change_zikir))
document.getElementById("btn-quick-target").addEventListener("click", create_proxy(on_open_setting))
document.getElementById("btn-open-download").addEventListener("click", create_proxy(lambda e: open_modal("modal-download")))
document.getElementById("close-download").addEventListener("click", create_proxy(lambda e: close_modal("modal-download")))
document.getElementById("btn-download-backup").addEventListener("click", create_proxy(on_download_backup))
document.getElementById("btn-open-setting").addEventListener("click", create_proxy(on_open_setting))
document.getElementById("close-setting").addEventListener("click", create_proxy(lambda e: close_modal("modal-setting")))
document.getElementById("preset-33").addEventListener("click", create_proxy(lambda e: set_preset_target(33)))
document.getElementById("preset-99").addEventListener("click", create_proxy(lambda e: set_preset_target(99)))
document.getElementById("preset-100").addEventListener("click", create_proxy(lambda e: set_preset_target(100)))
document.getElementById("preset-1000").addEventListener("click", create_proxy(lambda e: set_preset_target(1000)))
document.getElementById("set-bg-file").addEventListener("change", create_proxy(on_bg_file_change))
document.getElementById("btn-save-setting").addEventListener("click", create_proxy(on_save_setting))
document.getElementById("btn-test-audio").addEventListener("click", create_proxy(lambda e: trigger_feedback()))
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

saved_st = localStorage.getItem("tasbih_settings")
if saved_st:
    state["settings"].update(json.loads(saved_st))
    state["target"] = int(state["settings"].get("custom_target", 33))

saved_user = localStorage.getItem("tasbih_active_user")
users_db = get_users()
if saved_user and saved_user in users_db:
    state["current_user"] = saved_user
    state["session_count"] = users_db[saved_user].get("session_count", 0)
    state["total_count"] = users_db[saved_user].get("total_count", 0)
    state["target"] = users_db[saved_user].get("target", state["target"])
    th = users_db[saved_user].get("theme", {})
    state["shape"] = th.get("shape", "shape-classic")
    state["color"] = th.get("color", "emerald")
    state["texture"] = th.get("texture", "tex-glossy")
    state["diamonds"] = th.get("diamonds", 24)
else:
    state["total_count"] = int(localStorage.getItem("tasbih_guest_total") or 0)

apply_visuals()
update_ui()
