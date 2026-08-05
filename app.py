"""
Puxa Vídeo — Baixador + Encaixe em Template
----------------------------------------------------
Aba 1: cola links, baixa e opcionalmente limpa metadados.
Aba 2: sobe um template com área de green screen, sobe vídeo(s),
       ajusta velocidade/cor e encaixa tudo dentro do template.
"""

import os
import re
import zipfile
import tempfile
import subprocess
import numpy as np
import streamlit as st
import yt_dlp
from PIL import Image, ImageDraw

st.set_page_config(page_title="Puxa Vídeo", page_icon="📥", layout="wide")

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
.stTextArea textarea {
    background: var(--surface-2) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    color: var(--text) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.86rem !important;
    padding: 1rem !important;
}
.stTextArea textarea:focus {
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
        "outtmpl": os.path.join(pasta_destino, "%(title).80s.%(ext)s"),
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
    largura = x1 - x0
    altura = y1 - y0
    # garante dimensões pares (necessário pra codecs de vídeo)
    largura -= largura % 2
    altura -= altura % 2
    return {"x": x0, "y": y0, "w": largura, "h": altura, "img_w": img.width, "img_h": img.height}


def gerar_preview_zona(caminho_imagem, zona):
    img = Image.open(caminho_imagem).convert("RGB")
    draw = ImageDraw.Draw(img)
    draw.rectangle(
        [zona["x"], zona["y"], zona["x"] + zona["w"], zona["y"] + zona["h"]],
        outline=(255, 60, 60), width=6,
    )
    return img


def tem_audio(caminho_video: str) -> bool:
    comando = [
        "ffprobe", "-v", "error", "-select_streams", "a",
        "-show_entries", "stream=index", "-of", "csv=p=0", caminho_video,
    ]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    return bool(resultado.stdout.strip())


def aplicar_template(caminho_video, caminho_template, zona, velocidade, brilho, contraste,
                      saturacao, espelhar, caminho_saida):
    zw, zh, zx, zy = zona["w"], zona["h"], zona["x"], zona["y"]

    filtro_video = "[1:v]"
    if espelhar:
        filtro_video += "hflip,"
    filtro_video += f"setpts=PTS/{velocidade},"
    filtro_video += f"eq=brightness={brilho}:contrast={contraste}:saturation={saturacao},"
    filtro_video += f"scale={zw}:{zh}:force_original_aspect_ratio=increase,"
    filtro_video += f"crop={zw}:{zh}[fit];"
    filtro_video += f"[0:v][fit]overlay={zx}:{zy}[outv]"

    audio_presente = tem_audio(caminho_video)

    comando = ["ffmpeg", "-y", "-i", caminho_template, "-i", caminho_video]

    if audio_presente:
        filtro_completo = filtro_video + f";[1:a]atempo={velocidade}[outa]"
        comando += [
            "-filter_complex", filtro_completo,
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-c:a", "aac", "-shortest",
            caminho_saida,
        ]
    else:
        comando += [
            "-filter_complex", filtro_video,
            "-map", "[outv]",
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
    col_t_esquerda, col_t_direita = st.columns([1, 1], gap="large")

    with col_t_esquerda:
        with st.container(border=True):
            st.markdown('<div class="card-title">🖼️ Seu template</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-subtitle">Envie o PNG do seu template com a área verde '
                '(green screen). A gente detecta a área automaticamente.</div>', unsafe_allow_html=True,
            )
            template_arquivo = st.file_uploader("Template (PNG)", type=["png"], key="upload_template")

            zona_detectada = None
            caminho_template_local = None

            if template_arquivo is not None:
                pasta_template = tempfile.mkdtemp()
                caminho_template_local = os.path.join(pasta_template, "template.png")
                with open(caminho_template_local, "wb") as f:
                    f.write(template_arquivo.getbuffer())

                zona_detectada = detectar_zona_verde(caminho_template_local)

                if zona_detectada:
                    preview = gerar_preview_zona(caminho_template_local, zona_detectada)
                    st.image(preview, caption=(
                        f"Área detectada: {zona_detectada['w']}×{zona_detectada['h']}px "
                        f"em x={zona_detectada['x']}, y={zona_detectada['y']}"
                    ), use_container_width=True)

                    with st.expander("Ajustar área manualmente"):
                        st.caption("Só mexa aqui se a área detectada automaticamente não ficou certa.")
                        zona_detectada["x"] = st.number_input("X (posição horizontal)", value=zona_detectada["x"], step=2)
                        zona_detectada["y"] = st.number_input("Y (posição vertical)", value=zona_detectada["y"], step=2)
                        zona_detectada["w"] = st.number_input("Largura", value=zona_detectada["w"], step=2)
                        zona_detectada["h"] = st.number_input("Altura", value=zona_detectada["h"], step=2)
                else:
                    st.error("Não consegui detectar uma área verde nesse template. Verifique se o green screen está bem saturado (verde puro).")

        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<div class="card-title">🎞️ Vídeo(s) pra encaixar</div>', unsafe_allow_html=True)
            videos_template = st.file_uploader(
                "Vídeos", type=["mp4", "mov", "mkv", "avi", "webm"],
                accept_multiple_files=True, label_visibility="collapsed", key="upload_videos_template",
            )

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

            st.markdown('<div style="margin-top:0.8rem;"></div>', unsafe_allow_html=True)
            aplicar = st.button("🎬  Aplicar Template")

    # ---------------- Resultado: aplicação do template ----------------
    if aplicar:
        if not template_arquivo or not zona_detectada:
            st.error("Envie um template válido primeiro.")
        elif not videos_template:
            st.error("Envie pelo menos um vídeo pra encaixar no template.")
        else:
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
                        caminho_video_local, caminho_template_local, zona_detectada,
                        velocidade, brilho, contraste, saturacao, espelhar, caminho_saida,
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
