import tkinter as tk
from tkinter import messagebox
from PIL import ImageTk, Image, ImageSequence, ImageOps
import pygame
import random
import os
import sys
import time
import platform

# ---------------- Recursos PyInstaller ----------------
def resource_path(rel_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.abspath("."), rel_path)

# ---------------- Personalização ----------------
CREATOR_NAME = "Nicollas"    # seu nome (autor do presente)
BROTHER_NAME = "Irmão"       # nome/alcunha do aniversariante (ex.: "Gabriel")

# ---------------- Paleta & Tipografia ----------------
BG         = "#0B0F14"
TEXT       = "#E6F1FF"
ACCENT     = "#00E5FF"
ACCENT_2   = "#FF6EC7"
ACCENT_3   = "#FFD166"
DANGER     = "#FF3B30"
MUTED      = "#12202A"

FONT_FAMILY= ("Consolas", 28, "bold")
FONT_BTN   = ("Consolas", 22, "bold")
FONT_TITLE = ("Consolas", 42, "bold")
FONT_CRAWL = ("Consolas", 32, "bold")

# ---------------- Mídia ----------------
BOLO_IMG      = resource_path("bolo.png")
GIF_FUNDO     = resource_path("matrix.gif")       # opcional
QR_IMG        = resource_path("qrcode.png")       # opcional
SOM_RISADA    = resource_path("risada.mp3")       # opcional (efeitos)
SOM_BUZINA    = resource_path("buzina.mp3")       # opcional (efeitos)
SOM_PARABENS  = resource_path("parabens.mp3")     # opcional (efeitos)
JUMPSCARE_IMG = resource_path("jumpscare.png")    # opcional
BG_MUSIC      = resource_path("bg_music.mp3")     # <-- SUA MÚSICA LOCAL

FINAL_CRAWL = (
    "Feliz aniversário, meu irmão!\n\n"
    "Que teu novo ciclo venha carregado de saúde, coragem e vitórias. "
    "Tu és um presente que a vida me deu – parceiro de infância, cúmplice das loucuras, "
    "e referência de caráter. Obrigado por estar sempre junto, nas vitórias e nos perrengues.\n\n"
    "Que nunca te falte motivo pra sorrir, que os sonhos virem plano, e os planos virem realidade. "
    "Segue firme na caminhada: foco no que importa, cabeça erguida e coração leve. "
    "Hoje a festa é tua, mas a alegria é nossa de te ver brilhar.\n\n"
    "Conta comigo pra tudo. Sempre. Te amo, irmão!"
)

# ---------------- Janela ----------------
jan = tk.Tk()
jan.title("Surpresa")
jan.configure(bg=BG)
jan.attributes("-fullscreen", True)
jan.bind("<Escape>", lambda e: jan.destroy())
WIDTH = jan.winfo_screenwidth()
HEIGHT = jan.winfo_screenheight()

# ---------------- Fundo (GIF opcional) ----------------
bg_label = None
gif_frames = []
gif_idx = 0

def carregar_gif_fundo():
    global bg_label, gif_frames
    if os.path.exists(GIF_FUNDO):
        try:
            im = Image.open(GIF_FUNDO)
            for frame in ImageSequence.Iterator(im):
                fr = frame.convert("RGBA").resize((WIDTH, HEIGHT))
                gif_frames.append(ImageTk.PhotoImage(fr))
            bg_label = tk.Label(jan, image=gif_frames[0], bd=0)
            bg_label.place(x=0, y=0)
            animar_gif()
        except:
            pass

def animar_gif():
    global gif_idx
    if not gif_frames:
        return
    gif_idx = (gif_idx + 1) % len(gif_frames)
    bg_label.configure(image=gif_frames[gif_idx])
    jan.after(60, animar_gif)

carregar_gif_fundo()

# ---------------- Áudio (pygame) ----------------
pygame.mixer.init()
SOUNDS = {}

def _beep(freq=800, dur_ms=150):
    if platform.system() == "Windows":
        try:
            import winsound
            winsound.Beep(int(freq), int(dur_ms))
        except:
            pass

def preload_sounds():
    for key, path in [("laugh", SOM_RISADA), ("honk", SOM_BUZINA), ("pop", SOM_PARABENS)]:
        if os.path.exists(path):
            try:
                SOUNDS[key] = pygame.mixer.Sound(path)
            except Exception as e:
                print(f"[WARN] Falha carregando {path}: {e}")
preload_sounds()

def sfx(name, volume=0.9):
    snd = SOUNDS.get(name)
    if snd:
        try:
            snd.set_volume(volume); snd.play(); return
        except Exception as e:
            print(f"[WARN] Falha no sfx '{name}': {e}")
    # fallback beep
    if name == "laugh": _beep(1000,120)
    elif name == "honk": _beep(600,180)
    else: _beep(900,100)

def play_local_bg(mp3_path: str, volume: int = 70):
    """Toca MP3 local em loop como música de fundo."""
    if not os.path.exists(mp3_path):
        print("[WARN] bg_music.mp3 não encontrado; sem música de fundo.")
        return
    try:
        pygame.mixer.music.load(mp3_path)
        pygame.mixer.music.set_volume(volume/100.0)
        pygame.mixer.music.play(-1)  # loop
        print("[INFO] Música de fundo local OK (loop).")
    except Exception as e:
        print("[WARN] Falha no pygame.mixer:", e)

def stop_bg():
    try:
        pygame.mixer.music.stop()
    except:
        pass

# ---------------- Fotos (até 10) ----------------
def load_photos():
    # 1) Se houver pasta "fotos", carrega as primeiras 10 imagens (qualquer nome)
    fotos_dir = resource_path("fotos")
    paths = []
    if os.path.isdir(fotos_dir):
        for fn in sorted(os.listdir(fotos_dir)):
            if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                paths.append(os.path.join(fotos_dir, fn))
            if len(paths) >= 10:
                break
    else:
        # 2) Fallback: foto1.jpg ... foto10.jpg
        paths = [resource_path(f"foto{i}.jpg") for i in range(1,11)]
    return [p for p in paths if os.path.exists(p)]

FOTOS = load_photos()

# ---------------- Widgets principais ----------------
container = tk.Frame(jan, bg=BG)
container.place(relx=0.5, rely=0.5, anchor="center")

lbl = tk.Label(container, text="", fg=TEXT, bg=BG, font=FONT_FAMILY)
lbl.pack(pady=20)

btns = tk.Frame(container, bg=BG, width=900, height=360)
btns.pack()
btns.pack_propagate(False)

# ---------------- Helpers UI ----------------
def escrever_texto(texto: str, label: tk.Label, i: int = 0, vel_ms: int = 22):
    if i == 0: label.config(text="")
    if i < len(texto):
        label.config(text=texto[:i+1])
        jan.after(vel_ms, escrever_texto, texto, label, i+1, vel_ms)

def piscar_label(label: tk.Label, cor1: str, cor2: str, intervalo=520):
    atual = label.cget("fg")
    nova = cor1 if atual == cor2 else cor2
    label.config(fg=nova)
    jan.after(intervalo, piscar_label, label, cor1, cor2, intervalo)

def neon_button(master, text, cmd=None):
    b = tk.Button(master, text=text, command=cmd,
        bg=ACCENT, fg="#001018",
        activebackground=ACCENT_2, activeforeground="#1A0014",
        font=FONT_BTN, borderwidth=0, cursor="hand2",
        padx=24, pady=10)
    def on_enter(_): b.configure(bg=ACCENT_2, fg="#120010")
    def on_leave(_): b.configure(bg=ACCENT,   fg="#001018")
    b.bind("<Enter>", on_enter); b.bind("<Leave>", on_leave)
    return b

def limpar_botoes():
    for w in btns.winfo_children(): w.destroy()

def tremor():
    sfx("honk", volume=0.8)
    x = jan.winfo_x(); y = jan.winfo_y()
    for _ in range(6):
        jan.geometry(f"+{x+16}+{y}"); jan.update()
        jan.geometry(f"+{x-16}+{y}"); jan.update()
    jan.geometry(f"+{x}+{y}")

def piscar_tela(cor1=MUTED, cor2=BG, vezes=4, delay=80):
    for _ in range(vezes):
        jan.configure(bg=cor1); jan.update(); jan.after(delay)
        jan.configure(bg=cor2); jan.update(); jan.after(delay)

# ------------- Botão que foge (robusto) -------------
_last_flee = {"t": 0}
def pointer_xy(widget):
    try: return widget.winfo_pointerx(), widget.winfo_pointery()
    except: return 0, 0
def widget_bbox_on_screen(widget):
    widget.update_idletasks()
    x = widget.winfo_rootx(); y = widget.winfo_rooty()
    w = widget.winfo_width(); h = widget.winfo_height()
    return (x, y, x + w, y + h)
def is_pointer_over(widget):
    px, py = pointer_xy(widget)
    x1, y1, x2, y2 = widget_bbox_on_screen(widget)
    return (x1 <= px <= x2) and (y1 <= py <= y2)
def place_button_safe(btn, host_frame):
    host_frame.update_idletasks()
    w = host_frame.winfo_width(); h = host_frame.winfo_height()
    bw, bh = 160, 60
    for _ in range(20):
        nx = random.randint(0, max(0, w - bw))
        ny = random.randint(0, max(0, h - bh))
        btn.place(x=nx, y=ny); jan.update_idletasks()
        if not is_pointer_over(btn): return
def flee_to_random(btn, host_frame):
    now = time.time()
    if now - _last_flee["t"] < 0.30: return
    _last_flee["t"] = now
    host_frame.update_idletasks()
    w = host_frame.winfo_width(); h = host_frame.winfo_height()
    bw = btn.winfo_width() or 160; bh = btn.winfo_height() or 60
    for _ in range(30):
        nx = random.randint(0, max(0, w - bw))
        ny = random.randint(0, max(0, h - bh))
        btn.place(x=nx, y=ny); jan.update_idletasks()
        if not is_pointer_over(btn): break
def enable_flee_after_delay(btn, host_frame, delay_ms=280):
    def _arm():
        if is_pointer_over(btn): flee_to_random(btn, host_frame)
        def on_enter(_):
            btn.config(text=random.choice(["HAHA","Aqui não!","Corre!","😈","Tenta aí!","Ops!"]))
            sfx("laugh", volume=0.85)
            flee_to_random(btn, host_frame)
        btn.bind("<Enter>", on_enter)
    jan.after(delay_ms, _arm)

# ---------------- Perguntas novas ----------------
def jumpscare_inicial():
    # Música de fundo local, em loop
    play_local_bg(BG_MUSIC, volume=75)

    if os.path.exists(JUMPSCARE_IMG):
        try:
            img = Image.open(JUMPSCARE_IMG).resize((WIDTH, HEIGHT))
            img_tk = ImageTk.PhotoImage(img)
            lbl_scare = tk.Label(jan, image=img_tk, bg=BG)
            lbl_scare.image = img_tk
            lbl_scare.place(x=0, y=0)
            sfx("laugh")
            jan.after(900, lambda: [lbl_scare.destroy(), pergunta_idade()])
            return
        except:
            pass
    pergunta_idade()

def pergunta_idade():
    limpar_botoes()
    lbl.config(fg=ACCENT_3)
    escrever_texto("Quantos anos você está fazendo hoje?", lbl)
    entrada = tk.Entry(btns, font=("Consolas", 24, "bold"),
                       bg="#0F1A22", fg=TEXT, insertbackground=ACCENT)
    entrada.place(x=330, y=140, width=180, height=46)
    def confirmar():
        idade = entrada.get().strip() or "??"
        tremor()
        messagebox.showinfo("😲", f"Bah, mas tá velho, hein… acabado! ({idade} anos)")
        primeira_pergunta()
    b = neon_button(btns, "Confirmar", confirmar)
    b.place(x=540, y=140)

# ---------------- Perguntas originais ----------------
def primeira_pergunta():
    limpar_botoes()
    lbl.config(fg=ACCENT)
    escrever_texto("Clique aqui se tiver coragem 🎁", lbl)
    piscar_label(lbl, ACCENT, ACCENT_2, 500)
    b = neon_button(btns, "CLIQUE AQUI", segunda_pergunta)
    b.place(x=450, y=160, anchor="center")

def segunda_pergunta():
    limpar_botoes()
    piscar_tela()
    lbl.config(fg=TEXT)
    escrever_texto("Tem hoje alguém de não aniversário?", lbl)
    bnao = neon_button(btns, "Não", ta_ligeiro)
    bnao.place(x=360, y=160, anchor="center")
    bsim = neon_button(btns, "Sim", None)
    place_button_safe(bsim, btns)
    enable_flee_after_delay(bsim, btns)
    bsim.bind("<Button-1>", lambda e: ler_direito())

def ta_ligeiro():
    tremor()
    messagebox.showinfo("😂", "Tá ligeiro hein?")
    pergunta_nicollas()

def ler_direito():
    messagebox.showinfo("😅", "Lê direito aí, campeão! 😜")
    pergunta_nicollas()

def pergunta_nicollas():
    limpar_botoes()
    lbl.config(fg=ACCENT_3)
    escrever_texto("Teu melhor amigo é o Nicollas?", lbl)
    bnao = neon_button(btns, "Não", None)
    place_button_safe(bnao, btns)
    enable_flee_after_delay(bnao, btns)
    bsim = neon_button(btns, "Sim", explosao_guris)
    bsim.place(x=540, y=160, anchor="center")

def explosao_guris():
    tremor()
    piscar_tela(DANGER, BG, vezes=8, delay=55)
    messagebox.showinfo("💥", "Bah… mas tu sabe que é os guris né? 💥")
    pergunta_carlos()

def pergunta_carlos():
    limpar_botoes()
    lbl.config(fg=ACCENT)
    escrever_texto("Teu nome é Carlos ou Gabriel?", lbl)
    bc = neon_button(btns, "Carlos", mostrar_terceiro_botao)
    bg = neon_button(btns, "Gabriel", mostrar_terceiro_botao)
    bc.place(x=420, y=160, anchor="center")
    bg.place(x=560, y=160, anchor="center")

def mostrar_terceiro_botao():
    limpar_botoes()
    tremor()
    lbl.config(fg=ACCENT_2)
    escrever_texto("Bah, mas tá velho mesmo… já esquecendo o próprio nome! 😂", lbl)
    b = neon_button(btns, "Carlos Gabriel", pergunta_bonito)
    b.place(x=490, y=160, anchor="center")

# ---------------- Perguntas novas 2 ----------------
def pergunta_bonito():
    limpar_botoes()
    lbl.config(fg=TEXT)
    escrever_texto("Quem é o mais bonito?", lbl)
    def escolheu_eu():
        tremor()
        for msg in ["Tem certeza?", "Certeza mesmo?", "Última chance…"]:
            messagebox.showinfo("🤔", msg)
        messagebox.showinfo("😂", f"HAHA! Errado. Todo mundo sabe que é o {CREATOR_NAME} 😎")
        pergunta_pronto()
    def escolheu_tu():
        messagebox.showinfo("😎", f"Sabia! {CREATOR_NAME} sempre impecável no drip.")
        pergunta_pronto()
    b1 = neon_button(btns, "Eu", escolheu_eu)
    b2 = neon_button(btns, "Tu", escolheu_tu)
    b1.place(x=420, y=160, anchor="center")
    b2.place(x=560, y=160, anchor="center")

def pergunta_pronto():
    limpar_botoes()
    lbl.config(fg=ACCENT_3)
    escrever_texto("Tá pronto pra surpresa?", lbl)
    bnao = neon_button(btns, "Não", None)
    place_button_safe(bnao, btns)
    enable_flee_after_delay(bnao, btns)
    def sim():
        for m in ["Preparado?", "Certeza?", "Agora vai!"]:
            messagebox.showinfo("🤔", m)
        fim()
    bsim = neon_button(btns, "Sim", sim)
    bsim.place(x=560, y=160, anchor="center")

# ---------------- Final (Canvas único) ----------------
def starwars_text(canvas, texto):
    crawl_id = canvas.create_text(
        WIDTH // 2, HEIGHT + 120,
        text=texto, fill=ACCENT,
        font=FONT_CRAWL, width=WIDTH - 240, justify="center"
    )
    canvas.tag_raise(crawl_id)
    def mover():
        x, y = canvas.coords(crawl_id)
        if y > -1400:
            canvas.move(crawl_id, 0, -3.2)
            jan.after(45, mover)
    mover()
    return crawl_id

def build_collage(paths, save_path="collage_final.png"):
    imgs = []
    for p in paths:
        if os.path.exists(p):
            try:
                imgs.append(Image.open(p).convert("RGB"))
            except:
                pass
    if not imgs: return None
    cols, rows = 5, 2
    thumb_w, thumb_h = 240, 240
    W = cols * thumb_w; H = rows * thumb_h
    collage = Image.new("RGB", (W, H), (10, 14, 20))
    for idx, im in enumerate(imgs[:cols*rows]):
        t = ImageOps.fit(im, (thumb_w, thumb_h), Image.LANCZOS)
        x = (idx % cols) * thumb_w
        y = (idx // cols) * thumb_h
        collage.paste(t, (x, y))
    collage.save(save_path)
    return save_path

def fim():
    for w in jan.winfo_children(): w.destroy()
    jan.configure(bg=BG)
    cv = tk.Canvas(jan, width=WIDTH, height=HEIGHT, bg=BG, highlightthickness=0)
    cv.pack(fill="both", expand=True)

    title_id = cv.create_text(
        WIDTH // 2, 80,
        text=f"🎂 Feliz Aniversário, {BROTHER_NAME}! 🎂",
        fill=ACCENT_3, font=FONT_TITLE
    )

    # Bolo
    if os.path.exists(BOLO_IMG):
        bolo_img_base = Image.open(BOLO_IMG).resize((360, 360))
        bolo_tk = ImageTk.PhotoImage(bolo_img_base)
        bolo_item = cv.create_image(WIDTH // 2, HEIGHT + 240, image=bolo_tk)
    else:
        bolo_img_base = None
        bolo_item = cv.create_text(WIDTH // 2, HEIGHT + 240, text="🎂",
                                   fill=ACCENT, font=("Consolas", 200, "bold"))
        bolo_tk = None

    # Confete
    def fconfete(canvas: tk.Canvas, n=120):
        cs = []
        cores = [ACCENT, ACCENT_2, ACCENT_3, "#7AE582", "#A0AEC0"]
        for _ in range(n):
            x = random.randint(0, WIDTH); y = random.randint(0, HEIGHT)
            c = random.choice(cores)
            cs.append(canvas.create_oval(x, y, x+8, y+8, fill=c, outline=c))
        def anim():
            for c in cs:
                canvas.move(c, 0, 7)
                if canvas.coords(c)[1] > HEIGHT:
                    canvas.move(c, 0, -HEIGHT-30)
            jan.after(55, anim)
        anim()
    fconfete(cv, n=120)

    # Subir bolo
    def subir(y=HEIGHT + 240):
        if y > HEIGHT // 2 + 60:
            cv.move(bolo_item, 0, -26)
            jan.after(28, subir, y - 26)
    subir()

    # Girar bolo
    if bolo_img_base:
        angle = [0]
        def girar_bolo():
            angle[0] = (angle[0] + 10) % 360
            img_rot = bolo_img_base.rotate(angle[0], expand=True)
            bolo_tk2 = ImageTk.PhotoImage(img_rot)
            cv.itemconfig(bolo_item, image=bolo_tk2)
            cv.bolo_tk2 = bolo_tk2
            jan.after(100, girar_bolo)
        girar_bolo()

    # Carrossel central girando
    fotos_pil = []
    for p in FOTOS:
        try:
            im = Image.open(p).convert("RGBA").resize((380, 380))
            fotos_pil.append(im)
        except:
            pass

    if fotos_pil:
        idx = [0]; ang = [0]
        tkimg = ImageTk.PhotoImage(fotos_pil[idx[0]])
        foto_item = cv.create_image(WIDTH // 2, HEIGHT // 2 - 210, image=tkimg)
        cv.foto_ref = tkimg
        def rotar():
            if not fotos_pil: return
            ang[0] = (ang[0] + 7) % 360
            base = fotos_pil[idx[0]]
            rot = base.rotate(ang[0], expand=True)
            scale = 1.0 + 0.05 * (abs(180 - ang[0]) / 180)
            w = int(rot.width * scale); h = int(rot.height * scale)
            rot = rot.resize((min(w, 520), min(h, 520)), Image.LANCZOS)
            tkp = ImageTk.PhotoImage(rot)
            cv.itemconfig(foto_item, image=tkp)
            cv.foto_ref = tkp
            jan.after(60, rotar)
        def trocar():
            if not fotos_pil: return
            idx[0] = (idx[0] + 1) % len(fotos_pil)
            jan.after(1600, trocar)
        rotar(); jan.after(1600, trocar)

    # Texto Star Wars (por cima)
    crawl_id = starwars_text(cv, FINAL_CRAWL)
    cv.tag_raise(title_id); cv.tag_raise(crawl_id)

    # Colagem final após ~14s
    def mostrar_collage():
        path = build_collage(FOTOS, "collage_final.png")
        if path and os.path.exists(path):
            try:
                coll = Image.open(path)
                tkc = ImageTk.PhotoImage(coll)
                col_item = cv.create_image(WIDTH//2, HEIGHT//2 + 120, image=tkc)
                cv.col_ref = tkc
                cv.tag_raise(col_item)
                # Se quiser trocar a trilha no final:
                # stop_bg()
                # play_local_bg(SOM_PARABENS, volume=85)
            except:
                pass
    jan.after(14000, mostrar_collage)

    # QR opcional
    if os.path.exists(QR_IMG):
        try:
            qr = Image.open(QR_IMG).resize((180, 180))
            qr_tk = ImageTk.PhotoImage(qr)
            qr_item = cv.create_image(WIDTH - 200, HEIGHT - 220, image=qr_tk)
            txt_qr = cv.create_text(WIDTH - 200, HEIGHT - 40, text="Escaneie seu presente 😈",
                                    fill=ACCENT_2, font=("Consolas", 18, "bold"))
            cv.qr_ref = qr_tk
            cv.tag_raise(qr_item); cv.tag_raise(txt_qr)
        except:
            pass

# ---------------- Fluxo inicial ----------------
def iniciar():
    jumpscare_inicial()

iniciar()
jan.mainloop()
