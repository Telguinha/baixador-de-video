"""
Puxa Vídeo — Baixador + Encaixe em Template com Texto
----------------------------------------------------------
Aba 1: cola links, baixa e opcionalmente limpa metadados.
Aba 2: sobe um template, arrasta o vídeo e o texto de destaque
       direto em cima de uma prévia visual, ajusta velocidade/cor,
       e gera o vídeo final encaixado.
"""

import os
import re
import zipfile
import tempfile
import subprocess
import numpy as np
import streamlit as st
import yt_dlp
from PIL import Image, ImageDraw, ImageFont
from streamlit_drawable_canvas import st_canvas

st.set_page_config(page_title="Puxa Vídeo", page_icon="📥", layout="wide")

DIRETORIO_APP = os.path.dirname(os.path.abspath(__file__))
FONTE_PADRAO = os.path.join(DIRETORIO_APP, "Montserrat-ExtraBold.ttf")

# ----------------------------------------------------------------------------
# CSS — identidade visual
# ----------------------------------------------------------------------------
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@600;700;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">

<style>
:root {
    --bg: #0F1117;
    --surface: #171A24;
    --surface-2: #1E2230;
    --border: #2A2E3D;
    --text: #F5F6FA;
    --muted: #9096AC;
    --grad-start: #8B5CF6;
    --grad-end: #22D3EE;
    --success: #4ADE80;
    --error: #FB7185;
    --warning: #FBBF24;
}

.stApp {
    background:
        radial-gradient(circle at 10% 0%, rgba(139, 92, 246, 0.12), transparent 40%),
        radial-gradient(circle at 90% 10%, rgba(34, 211, 238, 0.10), transparent 40%),
        var(--bg);
    font-family: 'Inter', sans-serif;
    color: var(--text);
}

#MainMenu, footer, header {visibility: hidden;}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
}

/* ---------- HERO ---------- */
.hero { text-align: center; padding: 1.2rem 1rem 0.8rem 1rem; }
.hero-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--grad-end);
    background: rgba(34, 211, 238, 0.08);
    border: 1px solid rgba(34, 211, 238, 0.25);
    padding: 0.3rem 0.8rem;
    border-radius: 999px;
    margin-bottom: 1rem;
}
.hero h1 {
    font-family: 'Sora', sans-serif;
    font-weight: 800;
    font-size: 2.5rem;
    line-height: 1.1;
    margin: 0 0 0.5rem 0;
    background: linear-gradient(135deg, #FFFFFF 30%, var(--grad-end) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p { color: var(--muted); font-size: 1rem; max-width: 480px; margin: 0 auto; }

.platforms { display: flex; justify-content: center; gap: 0.5rem; flex-wrap: wrap; margin: 1.1rem 0 0.3rem 0; }
.platform-chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--text);
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 0.35rem 0.7rem;
    border-radius: 8px;
}

/* ---------- TABS ---------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background: transparent;
    border-bottom: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 0.95rem;
    color: var(--muted);
    background: transparent;
    padding: 0.7rem 1.1rem;
    border-radius: 10px 10px 0 0;
}
.stTabs [aria-selected="true"] {
    color: var(--text) !important;
    background: linear-gradient(180deg, rgba(139,92,246,0.12), transparent) !important;
    border-bottom: 2px solid var(--grad-end) !important;
}

/* ---------- CARDS ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 18px !important;
    padding: 0.4rem !important;
}
.card-title {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 1.1rem;
    color: var(--text);
    margin-bottom: 0.2rem;
}
.card-subtitle { color: var(--muted); font-size: 0.85rem; margin-bottom: 1rem; }

.legend-row { display: flex; gap: 1rem; margin: -0.4rem 0 0.8rem 0; }
.legend-item { display: flex; align-items: center; gap: 0.35rem; font-size: 0.78rem; color: var(--muted); font-family: 'JetBrains Mono', monospace; }
.legend-dot { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

.section-label {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 0.8rem;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 1.2rem 0 0.5rem 2px;
}

/* ---------- TEXTAREA ---------- */
.stTextArea textarea, .stTextInput input {
    background: var(--surface-2) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    color: var(--text) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.86rem !important;
    padding: 0.9rem 1rem !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--grad-end) !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.15) !important;
}

/* ---------- RADIO PILLS ---------- */
div[role="radiogroup"] { gap: 0.5rem; }
div[role="radiogroup"] label {
    background: var(--surface-2);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 0.5rem 0.9rem !important;
    transition: all 0.15s ease;
}
div[role="radiogroup"] label:hover { border-color: var(--grad-end); }
div[role="radiogroup"] label:has(input:checked) {
    border-color: var(--grad-end);
    background: linear-gradient(135deg, rgba(139,92,246,0.18), rgba(34,211,238,0.18));
}

/* ---------- CHECKBOX ---------- */
.stCheckbox {
    background: var(--surface-2);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 0.6rem 0.9rem;
}

/* ---------- SLIDERS ---------- */
.stSlider [data-baseweb="slider"] > div > div {
    background: linear-gradient(90deg, var(--grad-start), var(--grad-end)) !important;
}

/* ---------- BUTTONS ---------- */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, var(--grad-start), var(--grad-end));
    color: #0B0D12;
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 1rem;
    border: none;
    border-radius: 14px;
    padding: 0.8rem 1rem;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    box-shadow: 0 8px 24px rgba(139, 92, 246, 0.25);
}
.stButton > button:hover { transform: translateY(2px); box-shadow: 0 4px 14px rgba(34, 211, 238, 0.3); }
.stButton > button p { font-family: 'Sora', sans-serif; font-weight: 700; }

.stDownloadButton > button {
    width: 100%;
    background: var(--surface-2);
    color: var(--text);
    border: 1.5px solid var(--grad-end);
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    border-radius: 14px;
    padding: 0.75rem 1rem;
}

.stProgress > div > div { background: linear-gradient(90deg, var(--grad-start), var(--grad-end)) !important; }

.result-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.55rem 0.85rem;
    margin-bottom: 0.35rem;
    font-size: 0.85rem;
}
.result-ok { border-left: 3px solid var(--success); }
.result-fail { border-left: 3px solid var(--error); }
.result-title { color: var(--text); }
.result-error { color: var(--muted); font-family: 'JetBrains Mono', monospace; font-size: 0.76rem; }

.legal-strip {
    text-align: center;
    color: var(--muted);
    font-size: 0.76rem;
    margin-top: 2rem;
    padding-top: 1rem;
    border-top: 1px solid var(--border);
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# HERO
# ----------------------------------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-badge">⚡ baixa, encaixa e edita — tudo num lugar</div>
    <h1>Puxa Vídeo</h1>
    <p>Cola o link, escolhe a qualidade, e se quiser, já encaixa direto no seu template.</p>
</div>
<div class="platforms">
    <span class="platform-chip">Instagram</span>
    <span class="platform-chip">TikTok</span>
    <span class="platform-chip">YouTube</span>
    <span class="platform-chip">Twitter / X</span>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# FUNÇÕES COMPARTILHADAS
# ----------------------------------------------------------------------------

def remover_metadados(caminho_video: str) -> bool:
    caminho_tmp = caminho_video + ".limpo.mp4"
    comando = [
        "ffmpeg", "-y", "-i", caminho_video,
        "-map_metadata", "-1",
        "-map_metadata:s", "-1",
        "-c", "copy",
        caminho_tmp,
    ]
    resultado = subprocess.run(comando, capture_output=True)
    if resultado.returncode == 0 and os.path.exists(caminho_tmp):
        os.replace(caminho_tmp, caminho_video)
        return True
    if os.path.exists(caminho_tmp):
        os.remove(caminho_tmp)
    return False


def baixar_todos(links, pasta_destino, formato, barra_progresso, texto_status, limpar_metadados=False):
    opcoes = {
        "outtmpl": os.path.join(pasta_destino, "%(title).60s [%(id)s].%(ext)s"),
        "format": formato,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }
    resultados = []
    total = len(links)
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        for i, link in enumerate(links, start=1):
            texto_status.markdown(
                f"<div style='color:var(--muted); font-family: JetBrains Mono, monospace; font-size:0.8rem;'>"
                f"Baixando {i} de {total}...</div>", unsafe_allow_html=True,
            )
            try:
                info = ydl.extract_info(link, download=True)
                caminho_arquivo = ydl.prepare_filename(info)
                caminho_mp4 = os.path.splitext(caminho_arquivo)[0] + ".mp4"
                caminho_final = caminho_mp4 if os.path.exists(caminho_mp4) else caminho_arquivo
                if limpar_metadados and os.path.exists(caminho_final):
                    remover_metadados(caminho_final)
                resultados.append((link, info.get("title", "vídeo"), True, None))
            except Exception as e:
                resultados.append((link, None, False, str(e)))
            barra_progresso.progress(i / total)
    return resultados


def detectar_zona_verde(caminho_imagem):
    """Detecta automaticamente o retângulo de green screen numa imagem de template."""
    img = Image.open(caminho_imagem).convert("RGB")
    arr = np.array(img)
    r, g, b = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int)
    mask = (g > 120) & (g - r > 25) & (g - b > 15)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    largura = max(x1 - x0, 2)
    altura = max(y1 - y0, 2)
    largura -= largura % 2
    altura -= altura % 2
    return {"x": x0, "y": y0, "w": largura, "h": altura}


def tem_audio(caminho_video: str) -> bool:
    comando = [
        "ffprobe", "-v", "error", "-select_streams", "a",
        "-show_entries", "stream=index", "-of", "csv=p=0", caminho_video,
    ]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    return bool(resultado.stdout.strip())


def extrair_primeiro_frame(caminho_video):
    caminho_frame = caminho_video + "_frame.jpg"
    comando = ["ffmpeg", "-y", "-i", caminho_video, "-frames:v", "1", "-q:v", "2", caminho_frame]
    resultado = subprocess.run(comando, capture_output=True)
    if resultado.returncode == 0 and os.path.exists(caminho_frame):
        return Image.open(caminho_frame).convert("RGB")
    return None


def caminho_para_ffmpeg(caminho: str) -> str:
    caminho = caminho.replace("\\", "/")
    caminho = caminho.replace(":", "\\:")
    return caminho


def escapar_texto_ffmpeg(texto: str) -> str:
    texto = texto.replace("\\", "\\\\")
    texto = texto.replace(":", "\\:")
    texto = texto.replace("'", "\u2019")
    texto = texto.replace("%", "\\%")
    return texto


def compor_preview(template_img, frame_img, video_rect, texto_config):
    """Gera uma imagem estática (template + frame do vídeo + texto) pra usar como
    fundo do canvas interativo e dar uma ideia visual de como vai ficar."""
    canvas_img = template_img.copy().convert("RGB")

    if frame_img is not None and video_rect:
        zw, zh = max(int(video_rect["w"]), 2), max(int(video_rect["h"]), 2)
        fw, fh = frame_img.size
        escala = max(zw / fw, zh / fh)
        novo_w, novo_h = max(int(fw * escala), 1), max(int(fh * escala), 1)
        frame_redim = frame_img.resize((novo_w, novo_h))
        left = max((novo_w - zw) // 2, 0)
        top = max((novo_h - zh) // 2, 0)
        frame_cortado = frame_redim.crop((left, top, left + zw, top + zh))
        canvas_img.paste(frame_cortado, (int(video_rect["x"]), int(video_rect["y"])))

    if texto_config and texto_config.get("habilitado") and texto_config.get("texto", "").strip():
        draw = ImageDraw.Draw(canvas_img)
        try:
            fonte = ImageFont.truetype(FONTE_PADRAO, texto_config["tamanho"])
        except Exception:
            fonte = ImageFont.load_default()
        tx, ty = int(texto_config["x"]), int(texto_config["y"])
        if texto_config.get("contorno"):
            cor_borda = texto_config["cor_contorno"]
            for dx in (-2, 0, 2):
                for dy in (-2, 0, 2):
                    if dx or dy:
                        draw.text((tx + dx, ty + dy), texto_config["texto"], font=fonte, fill=cor_borda)
        draw.text((tx, ty), texto_config["texto"], font=fonte, fill=texto_config["cor"])

    return canvas_img


def aplicar_template(caminho_video, caminho_template, zona, velocidade, brilho, contraste,
                      saturacao, espelhar, texto_config, caminho_saida):
    zw, zh, zx, zy = int(zona["w"]), int(zona["h"]), int(zona["x"]), int(zona["y"])

    filtro = "[1:v]"
    if espelhar:
        filtro += "hflip,"
    filtro += f"setpts=PTS/{velocidade},"
    filtro += f"eq=brightness={brilho}:contrast={contraste}:saturation={saturacao},"
    filtro += f"scale={zw}:{zh}:force_original_aspect_ratio=increase,"
    filtro += f"crop={zw}:{zh}[fit];"
    filtro += f"[0:v][fit]overlay={zx}:{zy}[base]"

    rotulo_final = "[base]"

    if texto_config and texto_config.get("habilitado") and texto_config.get("texto", "").strip() and os.path.exists(FONTE_PADRAO):
        fontfile_ff = caminho_para_ffmpeg(FONTE_PADRAO)
        texto_ff = escapar_texto_ffmpeg(texto_config["texto"])
        cor_ff = "0x" + texto_config["cor"].lstrip("#")
        tamanho = int(texto_config["tamanho"])
        tx, ty = int(texto_config["x"]), int(texto_config["y"])

        drawtext = (
            f"drawtext=fontfile='{fontfile_ff}':text='{texto_ff}':"
            f"fontsize={tamanho}:fontcolor={cor_ff}:x={tx}:y={ty}"
        )
        if texto_config.get("contorno"):
            cor_borda_ff = "0x" + texto_config["cor_contorno"].lstrip("#")
            drawtext += f":borderw=3:bordercolor={cor_borda_ff}"

        filtro += f";[base]{drawtext}[comtexto]"
        rotulo_final = "[comtexto]"

    audio_presente = tem_audio(caminho_video)
    comando = ["ffmpeg", "-y", "-i", caminho_template, "-i", caminho_video]

    if audio_presente:
        filtro_completo = filtro + f";[1:a]atempo={velocidade}[outa]"
        comando += [
            "-filter_complex", filtro_completo,
            "-map", rotulo_final, "-map", "[outa]",
            "-c:v", "libx264", "-c:a", "aac", "-shortest",
            caminho_saida,
        ]
    else:
        comando += [
            "-filter_complex", filtro,
            "-map", rotulo_final,
            "-c:v", "libx264", "-shortest",
            caminho_saida,
        ]

    resultado = subprocess.run(comando, capture_output=True, text=True)
    return resultado.returncode == 0, resultado.stderr


# ----------------------------------------------------------------------------
# ABAS
# ----------------------------------------------------------------------------
aba_baixar, aba_template = st.tabs(["⬇️  Baixar Vídeos", "🎬  Template & Edição"])

# ============================================================================
# ABA 1 — BAIXAR VÍDEOS
# ============================================================================
with aba_baixar:
    col_esquerda, col_direita = st.columns([1.4, 1], gap="large")

    with col_esquerda:
        with st.container(border=True):
            st.markdown('<div class="card-title">🔗 Cole os links</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Um link por linha. Aceita Instagram, TikTok, '
                'YouTube, Twitter/X e outros.</div>', unsafe_allow_html=True,
            )
            links_texto = st.text_area(
                "Links", height=220,
                placeholder="https://www.instagram.com/reel/xxxxxx/\nhttps://www.instagram.com/p/xxxxxx/",
                label_visibility="collapsed",
            )
            arquivo_txt = st.file_uploader("Ou envie um arquivo .txt com os links (um por linha)", type=["txt"])

            PADRAO_URL = re.compile(r"^https?://[^\s]+$")
            linhas = [l.strip() for l in links_texto.splitlines() if l.strip()]
            if arquivo_txt is not None:
                conteudo = arquivo_txt.read().decode("utf-8", errors="ignore")
                linhas += [l.strip() for l in conteudo.splitlines() if l.strip()]

            if linhas:
                validos = sum(1 for l in linhas if PADRAO_URL.match(l))
                invalidos = len(linhas) - validos
                cor = "var(--success)" if invalidos == 0 else "var(--warning)"
                st.markdown(
                    f"<div style='color:{cor}; font-family: JetBrains Mono, monospace; font-size:0.8rem; margin-top:-0.4rem;'>"
                    f"{validos} link(s) válido(s)" + (f" · {invalidos} parecem inválido(s)" if invalidos else "") +
                    "</div>", unsafe_allow_html=True,
                )

            st.markdown('<div style="margin-top:1.2rem;"></div>', unsafe_allow_html=True)
            iniciar = st.button("⬇  Baixar Agora")

    with col_direita:
        with st.container(border=True):
            st.markdown('<div class="card-title">⚙️ Opções</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Escolha a qualidade e se quer limpar os '
                'metadados automaticamente.</div>', unsafe_allow_html=True,
            )
            qualidade = st.radio(
                "Qualidade",
                ["Melhor disponível", "Full HD (1080p)", "HD (720p)", "Rápida (480p)"],
                label_visibility="collapsed",
            )
            MAPA_QUALIDADE = {
                "Melhor disponível": "bestvideo+bestaudio/best",
                "Full HD (1080p)": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
                "HD (720p)": "bestvideo[height<=720]+bestaudio/best[height<=720]",
                "Rápida (480p)": "bestvideo[height<=480]+bestaudio/best[height<=480]",
            }
            st.markdown('<div style="margin-top:0.6rem;"></div>', unsafe_allow_html=True)
            limpar_metadados_download = st.checkbox("🧹 Remover metadados dos vídeos baixados", value=True)

        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<div class="card-title">🧹 Vídeos que você já tem</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Envie vídeos editados no seu PC pra limpar os '
                'metadados antes de postar.</div>', unsafe_allow_html=True,
            )
            arquivos_video = st.file_uploader(
                "Envie um ou mais vídeos", type=["mp4", "mov", "mkv", "avi", "webm"],
                accept_multiple_files=True, label_visibility="collapsed", key="upload_limpeza",
            )
            limpar_agora = st.button("🧹  Limpar Metadados", key="btn_limpar")

    # ---------------- Resultado: download de links ----------------
    if iniciar:
        if not linhas:
            st.error("Cole pelo menos um link antes de continuar.")
        else:
            st.markdown('<div class="section-label">Baixando</div>', unsafe_allow_html=True)
            barra_progresso = st.progress(0)
            texto_status = st.empty()
            with tempfile.TemporaryDirectory() as pasta_tmp:
                resultados = baixar_todos(
                    linhas, pasta_tmp, MAPA_QUALIDADE[qualidade], barra_progresso, texto_status,
                    limpar_metadados=limpar_metadados_download,
                )
                texto_status.empty()
                sucesso = [r for r in resultados if r[2]]
                if sucesso:
                    st.success(f"✅ {len(sucesso)} de {len(linhas)} vídeo(s) baixado(s) com sucesso.")
                else:
                    st.error("Nenhum vídeo pôde ser baixado. Veja os detalhes abaixo.")
                for link, titulo, ok, erro in resultados:
                    if ok:
                        st.markdown(f'<div class="result-row result-ok">✅ <span class="result-title">{titulo}</span></div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="result-row result-fail">❌ <span class="result-error">{link}<br>{erro}</span></div>', unsafe_allow_html=True)
                if sucesso:
                    caminho_zip = os.path.join(pasta_tmp, "videos.zip")
                    with zipfile.ZipFile(caminho_zip, "w") as zipf:
                        for arquivo in os.listdir(pasta_tmp):
                            if arquivo != "videos.zip":
                                zipf.write(os.path.join(pasta_tmp, arquivo), arcname=arquivo)
                    with open(caminho_zip, "rb") as f:
                        st.download_button("📦  Baixar Todos (.zip)", data=f.read(), file_name="videos.zip", mime="application/zip")

    # ---------------- Resultado: limpeza de metadados ----------------
    if limpar_agora:
        if not arquivos_video:
            st.error("Envie pelo menos um vídeo antes de continuar.")
        else:
            st.markdown('<div class="section-label">Limpando Metadados</div>', unsafe_allow_html=True)
            barra_limpeza = st.progress(0)
            status_limpeza = st.empty()
            total = len(arquivos_video)
            with tempfile.TemporaryDirectory() as pasta_tmp2:
                caminhos_limpos = []
                for i, arquivo in enumerate(arquivos_video, start=1):
                    status_limpeza.markdown(
                        f"<div style='color:var(--muted); font-family: JetBrains Mono, monospace; font-size:0.8rem;'>"
                        f"Limpando {i} de {total}: {arquivo.name}</div>", unsafe_allow_html=True,
                    )
                    caminho_local = os.path.join(pasta_tmp2, arquivo.name)
                    with open(caminho_local, "wb") as f:
                        f.write(arquivo.getbuffer())
                    ok = remover_metadados(caminho_local)
                    if ok:
                        caminhos_limpos.append(caminho_local)
                        st.markdown(f'<div class="result-row result-ok">✅ <span class="result-title">{arquivo.name}</span></div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="result-row result-fail">❌ <span class="result-error">{arquivo.name} — não foi possível processar</span></div>', unsafe_allow_html=True)
                    barra_limpeza.progress(i / total)
                status_limpeza.empty()
                if caminhos_limpos:
                    if len(caminhos_limpos) == 1:
                        with open(caminhos_limpos[0], "rb") as f:
                            st.download_button("📦  Baixar Vídeo Limpo", data=f.read(), file_name=os.path.basename(caminhos_limpos[0]), mime="video/mp4")
                    else:
                        caminho_zip2 = os.path.join(pasta_tmp2, "videos_sem_metadados.zip")
                        with zipfile.ZipFile(caminho_zip2, "w") as zipf:
                            for caminho in caminhos_limpos:
                                zipf.write(caminho, arcname=os.path.basename(caminho))
                        with open(caminho_zip2, "rb") as f:
                            st.download_button("📦  Baixar Todos Limpos (.zip)", data=f.read(), file_name="videos_sem_metadados.zip", mime="application/zip")

# ============================================================================
# ABA 2 — TEMPLATE & EDIÇÃO
# ============================================================================
with aba_template:
    if not os.path.exists(FONTE_PADRAO):
        st.warning(
            "⚠️ Não encontrei o arquivo `Montserrat-ExtraBold.ttf` na mesma pasta do `app.py`. "
            "O texto de destaque não vai funcionar até você colocar esse arquivo ali."
        )

    col_t_esquerda, col_t_direita = st.columns([1.15, 1], gap="large")

    caminho_template_local = None
    template_img = None
    zona_detectada = None
    caminho_primeiro_video = None

    # ---------------- COLUNA ESQUERDA: template + vídeos ----------------
    with col_t_esquerda:
        with st.container(border=True):
            st.markdown('<div class="card-title">🖼️ Template</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Envie o PNG do seu template com a área verde. '
                'A área é detectada automaticamente.</div>', unsafe_allow_html=True,
            )
            template_arquivo = st.file_uploader("Template (PNG)", type=["png"], key="upload_template")

            if template_arquivo is not None:
                pasta_template = tempfile.mkdtemp()
                caminho_template_local = os.path.join(pasta_template, "template.png")
                with open(caminho_template_local, "wb") as f:
                    f.write(template_arquivo.getbuffer())

                template_img = Image.open(caminho_template_local).convert("RGB")
                zona_detectada = detectar_zona_verde(caminho_template_local)

                if not zona_detectada:
                    st.error("Não consegui detectar uma área verde nesse template.")

        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<div class="card-title">🎞️ Vídeo(s) pra encaixar</div>', unsafe_allow_html=True)
            videos_template = st.file_uploader(
                "Vídeos", type=["mp4", "mov", "mkv", "avi", "webm"],
                accept_multiple_files=True, label_visibility="collapsed", key="upload_videos_template",
            )
            if videos_template:
                pasta_preview = tempfile.mkdtemp()
                caminho_primeiro_video = os.path.join(pasta_preview, videos_template[0].name)
                with open(caminho_primeiro_video, "wb") as f:
                    f.write(videos_template[0].getbuffer())

        # placeholder reservado aqui — preenchido depois de ler as opções de texto
        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="card-title">🖱️ Ajuste visual</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Arraste e redimensione os retângulos direto '
                'na prévia.</div>', unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="legend-row">'
                '<span class="legend-item"><span class="legend-dot" style="background:#FF3B3B;"></span>vídeo</span>'
                '<span class="legend-item"><span class="legend-dot" style="background:#22D3EE;"></span>texto</span>'
                '</div>', unsafe_allow_html=True,
            )
            canvas_placeholder = st.empty()

    # ---------------- COLUNA DIREITA: ajustes + texto ----------------
    with col_t_direita:
        with st.container(border=True):
            st.markdown('<div class="card-title">⚙️ Ajustes</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Pequenas variações ajudam a evitar detecção de '
                'conteúdo duplicado.</div>', unsafe_allow_html=True,
            )
            velocidade = st.slider(
                "Velocidade", min_value=1.00, max_value=1.50, value=1.02, step=0.01,
                help="Você mencionou usar entre 1.01x e 1.03x — deixei 1.02x como padrão.",
            )
            st.markdown(
                f"<div style='color:var(--grad-end); font-family: JetBrains Mono, monospace; font-size:0.85rem; margin-top:-0.6rem;'>{velocidade:.2f}x</div>",
                unsafe_allow_html=True,
            )
            with st.expander("Cor e filtro", expanded=True):
                brilho = st.slider("Brilho", -0.3, 0.3, 0.0, 0.01)
                contraste = st.slider("Contraste", 0.5, 1.8, 1.05, 0.01)
                saturacao = st.slider("Saturação", 0.0, 2.5, 1.1, 0.01)
            with st.expander("Extras (anti-duplicidade)"):
                espelhar = st.checkbox("🪞 Espelhar vídeo (mirror horizontal)", value=False)

        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<div class="card-title">🔤 Texto de destaque</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Fonte Montserrat ExtraBold. A posição é ajustada '
                'arrastando o retângulo azul na prévia ao lado.</div>', unsafe_allow_html=True,
            )
            texto_habilitado = st.checkbox("Adicionar texto de destaque", value=False)
            texto_conteudo = st.text_input(
                "Texto", placeholder="Ex: VOCÊ NÃO VAI ACREDITAR NISSO",
                label_visibility="collapsed", disabled=not texto_habilitado,
            )
            col_tam, col_cor = st.columns(2)
            with col_tam:
                tamanho_fonte = st.slider("Tamanho", 20, 140, 64, 2, disabled=not texto_habilitado)
            with col_cor:
                cor_texto = st.color_picker("Cor", "#FFFFFF", disabled=not texto_habilitado)
            contorno_ativo = st.checkbox("Contorno (outline)", value=True, disabled=not texto_habilitado)
            cor_contorno = st.color_picker(
                "Cor do contorno", "#000000", disabled=(not texto_habilitado or not contorno_ativo),
            )

        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)
        aplicar = st.button("🎬  Aplicar Template")

    # ---------------- CANVAS INTERATIVO (usa dados das duas colunas) ----------------
    if zona_detectada and template_img is not None:
        chave_template = template_arquivo.name if template_arquivo else "template"

        # (re)inicializa as posições quando um novo template é enviado
        if st.session_state.get("template_atual") != chave_template:
            st.session_state["template_atual"] = chave_template
            st.session_state["video_rect"] = dict(zona_detectada)
            st.session_state["texto_rect"] = {
                "x": zona_detectada["x"],
                "y": max(zona_detectada["y"] - 130, 10),
                "w": zona_detectada["w"],
                "h": 100,
            }

        video_rect = st.session_state["video_rect"]
        texto_rect = st.session_state["texto_rect"]

        frame_preview = None
        if caminho_primeiro_video:
            chave_frame = caminho_primeiro_video
            if st.session_state.get("frame_cache_key") != chave_frame:
                st.session_state["frame_cache_img"] = extrair_primeiro_frame(caminho_primeiro_video)
                st.session_state["frame_cache_key"] = chave_frame
            frame_preview = st.session_state.get("frame_cache_img")

        texto_config = {
            "habilitado": texto_habilitado,
            "texto": texto_conteudo,
            "tamanho": tamanho_fonte,
            "cor": cor_texto,
            "contorno": contorno_ativo,
            "cor_contorno": cor_contorno,
            "x": texto_rect["x"],
            "y": texto_rect["y"],
        }

        imagem_fundo = compor_preview(template_img, frame_preview, video_rect, texto_config)

        LARGURA_CANVAS = 360
        escala = LARGURA_CANVAS / template_img.width
        altura_canvas = int(template_img.height * escala)
        imagem_fundo_reduzida = imagem_fundo.resize((LARGURA_CANVAS, altura_canvas))

        objetos_iniciais = {
            "version": "4.4.0",
            "objects": [
                {
                    "type": "rect",
                    "left": video_rect["x"] * escala,
                    "top": video_rect["y"] * escala,
                    "width": video_rect["w"] * escala,
                    "height": video_rect["h"] * escala,
                    "fill": "rgba(255,59,59,0.12)",
                    "stroke": "#FF3B3B",
                    "strokeWidth": 2,
                },
                {
                    "type": "rect",
                    "left": texto_rect["x"] * escala,
                    "top": texto_rect["y"] * escala,
                    "width": texto_rect["w"] * escala,
                    "height": texto_rect["h"] * escala,
                    "fill": "rgba(34,211,238,0.12)",
                    "stroke": "#22D3EE",
                    "strokeWidth": 2,
                },
            ],
        }

        with canvas_placeholder.container():
            resultado_canvas = st_canvas(
                background_image=imagem_fundo_reduzida,
                height=altura_canvas,
                width=LARGURA_CANVAS,
                drawing_mode="transform",
                initial_drawing=objetos_iniciais,
                update_streamlit=True,
                key=f"canvas_{chave_template}",
            )

            if resultado_canvas.json_data is not None:
                objetos = resultado_canvas.json_data.get("objects", [])
                if len(objetos) >= 1:
                    o = objetos[0]
                    novo_w = max(int(o["width"] * o.get("scaleX", 1) / escala), 20)
                    novo_h = max(int(o["height"] * o.get("scaleY", 1) / escala), 20)
                    novo_w -= novo_w % 2
                    novo_h -= novo_h % 2
                    st.session_state["video_rect"] = {
                        "x": max(int(o["left"] / escala), 0),
                        "y": max(int(o["top"] / escala), 0),
                        "w": novo_w,
                        "h": novo_h,
                    }
                if len(objetos) >= 2:
                    o = objetos[1]
                    st.session_state["texto_rect"] = {
                        "x": max(int(o["left"] / escala), 0),
                        "y": max(int(o["top"] / escala), 0),
                        "w": max(int(o["width"] * o.get("scaleX", 1) / escala), 20),
                        "h": max(int(o["height"] * o.get("scaleY", 1) / escala), 20),
                    }

            with st.expander("Ajustar posição manualmente (fallback)"):
                st.caption("Use só se o arraste não estiver funcionando direito no seu navegador.")
                cva, cvb = st.columns(2)
                with cva:
                    st.session_state["video_rect"]["x"] = st.number_input("Vídeo — X", value=st.session_state["video_rect"]["x"], step=2, key="vx")
                    st.session_state["video_rect"]["y"] = st.number_input("Vídeo — Y", value=st.session_state["video_rect"]["y"], step=2, key="vy")
                    st.session_state["video_rect"]["w"] = st.number_input("Vídeo — Largura", value=st.session_state["video_rect"]["w"], step=2, key="vw")
                    st.session_state["video_rect"]["h"] = st.number_input("Vídeo — Altura", value=st.session_state["video_rect"]["h"], step=2, key="vh")
                with cvb:
                    st.session_state["texto_rect"]["x"] = st.number_input("Texto — X", value=st.session_state["texto_rect"]["x"], step=2, key="tx")
                    st.session_state["texto_rect"]["y"] = st.number_input("Texto — Y", value=st.session_state["texto_rect"]["y"], step=2, key="ty")

    # ---------------- Resultado: aplicação do template ----------------
    if aplicar:
        if not template_arquivo or not zona_detectada:
            st.error("Envie um template válido primeiro.")
        elif not videos_template:
            st.error("Envie pelo menos um vídeo pra encaixar no template.")
        else:
            video_rect_final = st.session_state.get("video_rect", zona_detectada)
            texto_rect_final = st.session_state.get("texto_rect", {"x": zona_detectada["x"], "y": zona_detectada["y"]})
            texto_config_final = {
                "habilitado": texto_habilitado,
                "texto": texto_conteudo,
                "tamanho": tamanho_fonte,
                "cor": cor_texto,
                "contorno": contorno_ativo,
                "cor_contorno": cor_contorno,
                "x": texto_rect_final["x"],
                "y": texto_rect_final["y"],
            }

            st.markdown('<div class="section-label">Processando</div>', unsafe_allow_html=True)
            barra_t = st.progress(0)
            status_t = st.empty()
            total = len(videos_template)

            with tempfile.TemporaryDirectory() as pasta_tmp3:
                prontos = []
                for i, video in enumerate(videos_template, start=1):
                    status_t.markdown(
                        f"<div style='color:var(--muted); font-family: JetBrains Mono, monospace; font-size:0.8rem;'>"
                        f"Encaixando {i} de {total}: {video.name}</div>", unsafe_allow_html=True,
                    )
                    caminho_video_local = os.path.join(pasta_tmp3, video.name)
                    with open(caminho_video_local, "wb") as f:
                        f.write(video.getbuffer())

                    nome_saida = f"template_{os.path.splitext(video.name)[0]}.mp4"
                    caminho_saida = os.path.join(pasta_tmp3, nome_saida)

                    ok, erro = aplicar_template(
                        caminho_video_local, caminho_template_local, video_rect_final,
                        velocidade, brilho, contraste, saturacao, espelhar,
                        texto_config_final, caminho_saida,
                    )

                    if ok:
                        prontos.append(caminho_saida)
                        st.markdown(f'<div class="result-row result-ok">✅ <span class="result-title">{video.name}</span></div>', unsafe_allow_html=True)
                    else:
                        detalhe = (erro or "")[-300:]
                        st.markdown(f'<div class="result-row result-fail">❌ <span class="result-error">{video.name}<br>{detalhe}</span></div>', unsafe_allow_html=True)

                    barra_t.progress(i / total)

                status_t.empty()

                if prontos:
                    st.success(f"✅ {len(prontos)} de {total} vídeo(s) encaixado(s) no template.")
                    if len(prontos) == 1:
                        with open(prontos[0], "rb") as f:
                            st.download_button("📦  Baixar Vídeo Pronto", data=f.read(), file_name=os.path.basename(prontos[0]), mime="video/mp4")
                    else:
                        caminho_zip3 = os.path.join(pasta_tmp3, "videos_com_template.zip")
                        with zipfile.ZipFile(caminho_zip3, "w") as zipf:
                            for caminho in prontos:
                                zipf.write(caminho, arcname=os.path.basename(caminho))
                        with open(caminho_zip3, "rb") as f:
                            st.download_button("📦  Baixar Todos Prontos (.zip)", data=f.read(), file_name="videos_com_template.zip", mime="application/zip")

# ----------------------------------------------------------------------------
# RODAPÉ / AVISO LEGAL
# ----------------------------------------------------------------------------
with st.expander("ℹ️ Termos de uso"):
    st.write(
        "Use este app apenas para baixar conteúdo próprio ou que você tem autorização "
        "de usar. Baixar e redistribuir conteúdo de terceiros sem permissão pode violar "
        "direitos autorais e os termos de uso das plataformas."
    )

st.markdown('<div class="legal-strip">Puxa Vídeo · uso pessoal · respeite os direitos autorais</div>', unsafe_allow_html=True)
