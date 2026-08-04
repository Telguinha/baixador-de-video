"""
Puxa Vídeo — Baixador de Vídeo com design próprio
----------------------------------------------------
Cole vários links, escolha a qualidade, puxe os vídeos pra fora da rede.
"""

import os
import re
import zipfile
import tempfile
import subprocess
import streamlit as st
import yt_dlp

st.set_page_config(page_title="Puxa Vídeo", page_icon="📥", layout="centered")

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
        radial-gradient(circle at 15% 0%, rgba(139, 92, 246, 0.12), transparent 40%),
        radial-gradient(circle at 85% 15%, rgba(34, 211, 238, 0.10), transparent 40%),
        var(--bg);
    font-family: 'Inter', sans-serif;
    color: var(--text);
}

/* esconde chrome padrão do streamlit */
#MainMenu, footer, header {visibility: hidden;}

/* ---------- HERO ---------- */
.hero {
    text-align: center;
    padding: 2.2rem 1rem 1.6rem 1rem;
}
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
    font-size: 2.6rem;
    line-height: 1.1;
    margin: 0 0 0.6rem 0;
    background: linear-gradient(135deg, #FFFFFF 30%, var(--grad-end) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p {
    color: var(--muted);
    font-size: 1.02rem;
    max-width: 480px;
    margin: 0 auto;
}

/* ---------- PLATFORM BADGES ---------- */
.platforms {
    display: flex;
    justify-content: center;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin: 1.4rem 0 0.4rem 0;
}
.platform-chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--text);
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 0.35rem 0.7rem;
    border-radius: 8px;
}

/* ---------- SECTION LABELS ---------- */
.section-label {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 0.85rem;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 1.6rem 0 0.5rem 2px;
}

/* ---------- TEXTAREA ---------- */
.stTextArea textarea {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    color: var(--text) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.88rem !important;
    padding: 1rem !important;
}
.stTextArea textarea:focus {
    border-color: var(--grad-end) !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.15) !important;
}

/* ---------- QUALITY PILLS (radio horizontal) ---------- */
div[role="radiogroup"] {
    gap: 0.6rem;
}
div[role="radiogroup"] label {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 0.55rem 1rem !important;
    transition: all 0.15s ease;
}
div[role="radiogroup"] label:hover {
    border-color: var(--grad-end);
}
div[role="radiogroup"] label:has(input:checked) {
    border-color: var(--grad-end);
    background: linear-gradient(135deg, rgba(139,92,246,0.15), rgba(34,211,238,0.15));
}

/* ---------- CTA BUTTON ---------- */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, var(--grad-start), var(--grad-end));
    color: #0B0D12;
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 1.02rem;
    border: none;
    border-radius: 14px;
    padding: 0.85rem 1rem;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    box-shadow: 0 8px 24px rgba(139, 92, 246, 0.25);
}
.stButton > button:hover {
    transform: translateY(2px);
    box-shadow: 0 4px 14px rgba(34, 211, 238, 0.3);
}
.stButton > button p {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
}

.stDownloadButton > button {
    width: 100%;
    background: var(--surface-2);
    color: var(--text);
    border: 1.5px solid var(--grad-end);
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    border-radius: 14px;
    padding: 0.8rem 1rem;
}

/* ---------- PROGRESS BAR ---------- */
.stProgress > div > div {
    background: linear-gradient(90deg, var(--grad-start), var(--grad-end)) !important;
}

/* ---------- RESULT ROWS ---------- */
.result-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.6rem 0.9rem;
    margin-bottom: 0.4rem;
    font-size: 0.88rem;
}
.result-ok { border-left: 3px solid var(--success); }
.result-fail { border-left: 3px solid var(--error); }
.result-title { color: var(--text); }
.result-error { color: var(--muted); font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; }

/* ---------- FOOTER LEGAL ---------- */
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
    <div class="hero-badge">⚡ download rápido, sem enrolação</div>
    <h1>Puxa Vídeo</h1>
    <p>Cola o link, escolhe a qualidade, puxa o vídeo pra fora da rede — sem passar por site nenhum.</p>
</div>
<div class="platforms">
    <span class="platform-chip">Instagram</span>
    <span class="platform-chip">TikTok</span>
    <span class="platform-chip">YouTube</span>
    <span class="platform-chip">Twitter / X</span>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# ENTRADA DE LINKS
# ----------------------------------------------------------------------------
st.markdown('<div class="section-label">Links</div>', unsafe_allow_html=True)

links_texto = st.text_area(
    "Links",
    height=170,
    placeholder="Cole os links aqui (um por linha) – Suporta Instagram, TikTok, YouTube, Twitter/X e mais.",
    label_visibility="collapsed",
)

arquivo_txt = st.file_uploader("Ou envie um arquivo .txt com os links (um por linha)", type=["txt"])

# validação em tempo real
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
        f"<div style='color:{cor}; font-family: JetBrains Mono, monospace; font-size:0.82rem; margin-top:-0.5rem;'>"
        f"{validos} link(s) válido(s)" + (f" · {invalidos} parecem inválido(s)" if invalidos else "") +
        "</div>",
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# QUALIDADE
# ----------------------------------------------------------------------------
st.markdown('<div class="section-label">Qualidade</div>', unsafe_allow_html=True)

qualidade = st.radio(
    "Qualidade",
    ["Melhor disponível", "Full HD (1080p)", "HD (720p)", "Rápida (480p)"],
    horizontal=True,
    label_visibility="collapsed",
)

MAPA_QUALIDADE = {
    "Melhor disponível": "bestvideo+bestaudio/best",
    "Full HD (1080p)": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "HD (720p)": "bestvideo[height<=720]+bestaudio/best[height<=720]",
    "Rápida (480p)": "bestvideo[height<=480]+bestaudio/best[height<=480]",
}

# ----------------------------------------------------------------------------
# OPÇÕES EXTRAS
# ----------------------------------------------------------------------------
limpar_metadados_download = st.checkbox(
    "🧹 Remover metadados dos vídeos baixados (data, GPS, dispositivo, autor)",
    value=True,
)

# ----------------------------------------------------------------------------
# BOTÃO / DOWNLOAD
# ----------------------------------------------------------------------------
st.markdown('<div style="margin-top:1.4rem;"></div>', unsafe_allow_html=True)
iniciar = st.button("⬇  Baixar Agora")


def remover_metadados(caminho_video: str) -> bool:
    """Remove metadados (data de criação, GPS, dispositivo, autor etc.) do vídeo.
    Reescreve o arquivo no lugar, sem recodificar (rápido)."""
    caminho_tmp = caminho_video + ".limpo.mp4"
    comando = [
        "ffmpeg", "-y", "-i", caminho_video,
        "-map_metadata", "-1",       # remove metadados globais
        "-map_metadata:s", "-1",     # remove metadados de cada stream (áudio/vídeo)
        "-c", "copy",                # copia sem recodificar = rápido e sem perda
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
                f"<div style='color:var(--muted); font-family: JetBrains Mono, monospace; font-size:0.82rem;'>"
                f"Baixando {i} de {total}...</div>",
                unsafe_allow_html=True,
            )
            try:
                info = ydl.extract_info(link, download=True)
                caminho_arquivo = ydl.prepare_filename(info)
                # o merge sempre gera .mp4 quando há junção de vídeo+áudio
                caminho_mp4 = os.path.splitext(caminho_arquivo)[0] + ".mp4"
                caminho_final = caminho_mp4 if os.path.exists(caminho_mp4) else caminho_arquivo

                if limpar_metadados and os.path.exists(caminho_final):
                    texto_status.markdown(
                        f"<div style='color:var(--muted); font-family: JetBrains Mono, monospace; font-size:0.82rem;'>"
                        f"Limpando metadados {i} de {total}...</div>",
                        unsafe_allow_html=True,
                    )
                    remover_metadados(caminho_final)

                resultados.append((link, info.get("title", "vídeo"), True, None))
            except Exception as e:
                resultados.append((link, None, False, str(e)))
            barra_progresso.progress(i / total)
    return resultados


if iniciar:
    if not linhas:
        st.error("Cole pelo menos um link antes de continuar.")
    else:
        barra_progresso = st.progress(0)
        texto_status = st.empty()

        with tempfile.TemporaryDirectory() as pasta_tmp:
            resultados = baixar_todos(
                linhas, pasta_tmp, MAPA_QUALIDADE[qualidade], barra_progresso, texto_status,
                limpar_metadados=limpar_metadados_download,
            )
            texto_status.empty()

            sucesso = [r for r in resultados if r[2]]
            falha = [r for r in resultados if not r[2]]

            if sucesso:
                st.success(f"✅ {len(sucesso)} de {len(linhas)} vídeo(s) baixado(s) com sucesso.")
            else:
                st.error("Nenhum vídeo pôde ser baixado. Veja os detalhes abaixo.")

            st.markdown('<div class="section-label">Resultado</div>', unsafe_allow_html=True)
            for link, titulo, ok, erro in resultados:
                if ok:
                    st.markdown(
                        f'<div class="result-row result-ok">✅ <span class="result-title">{titulo}</span></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="result-row result-fail">❌ <span class="result-error">{link}<br>{erro}</span></div>',
                        unsafe_allow_html=True,
                    )

            if sucesso:
                caminho_zip = os.path.join(pasta_tmp, "videos.zip")
                with zipfile.ZipFile(caminho_zip, "w") as zipf:
                    for arquivo in os.listdir(pasta_tmp):
                        if arquivo != "videos.zip":
                            zipf.write(os.path.join(pasta_tmp, arquivo), arcname=arquivo)

                with open(caminho_zip, "rb") as f:
                    st.download_button(
                        "📦  Baixar Todos (.zip)",
                        data=f.read(),
                        file_name="videos.zip",
                        mime="application/zip",
                    )

# ----------------------------------------------------------------------------
# LIMPAR METADADOS DE VÍDEOS PRÓPRIOS
# ----------------------------------------------------------------------------
st.markdown('<div class="section-label" style="margin-top:2.6rem;">Limpar Metadados de Vídeos Seus</div>', unsafe_allow_html=True)
st.markdown(
    '<p style="color:var(--muted); font-size:0.9rem; margin-top:-0.4rem;">'
    'Já tem os vídeos editados no seu PC? Envie aqui pra remover data, GPS, dispositivo e autor '
    'antes de postar.</p>',
    unsafe_allow_html=True,
)

arquivos_video = st.file_uploader(
    "Envie um ou mais vídeos",
    type=["mp4", "mov", "mkv", "avi", "webm"],
    accept_multiple_files=True,
    label_visibility="collapsed",
    key="upload_limpeza",
)

limpar_agora = st.button("🧹  Limpar Metadados", key="btn_limpar")

if limpar_agora:
    if not arquivos_video:
        st.error("Envie pelo menos um vídeo antes de continuar.")
    else:
        barra_limpeza = st.progress(0)
        status_limpeza = st.empty()
        total = len(arquivos_video)

        with tempfile.TemporaryDirectory() as pasta_tmp2:
            caminhos_limpos = []
            for i, arquivo in enumerate(arquivos_video, start=1):
                status_limpeza.markdown(
                    f"<div style='color:var(--muted); font-family: JetBrains Mono, monospace; font-size:0.82rem;'>"
                    f"Limpando {i} de {total}: {arquivo.name}</div>",
                    unsafe_allow_html=True,
                )
                caminho_local = os.path.join(pasta_tmp2, arquivo.name)
                with open(caminho_local, "wb") as f:
                    f.write(arquivo.getbuffer())

                ok = remover_metadados(caminho_local)
                if ok:
                    caminhos_limpos.append(caminho_local)
                    st.markdown(
                        f'<div class="result-row result-ok">✅ <span class="result-title">{arquivo.name}</span></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="result-row result-fail">❌ <span class="result-error">{arquivo.name} — não foi possível processar (formato pode não ser suportado)</span></div>',
                        unsafe_allow_html=True,
                    )
                barra_limpeza.progress(i / total)

            status_limpeza.empty()

            if caminhos_limpos:
                if len(caminhos_limpos) == 1:
                    with open(caminhos_limpos[0], "rb") as f:
                        st.download_button(
                            "📦  Baixar Vídeo Limpo",
                            data=f.read(),
                            file_name=os.path.basename(caminhos_limpos[0]),
                            mime="video/mp4",
                        )
                else:
                    caminho_zip2 = os.path.join(pasta_tmp2, "videos_sem_metadados.zip")
                    with zipfile.ZipFile(caminho_zip2, "w") as zipf:
                        for caminho in caminhos_limpos:
                            zipf.write(caminho, arcname=os.path.basename(caminho))
                    with open(caminho_zip2, "rb") as f:
                        st.download_button(
                            "📦  Baixar Todos Limpos (.zip)",
                            data=f.read(),
                            file_name="videos_sem_metadados.zip",
                            mime="application/zip",
                        )

# ----------------------------------------------------------------------------
# RODAPÉ / AVISO LEGAL
# ----------------------------------------------------------------------------
with st.expander("ℹ️ Termos de uso"):
    st.write(
        "Use este app apenas para baixar conteúdo próprio ou que você tem autorização "
        "de usar. Baixar e redistribuir conteúdo de terceiros sem permissão pode violar "
        "direitos autorais e os termos de uso das plataformas."
    )

st.markdown(
    '<div class="legal-strip">Puxa Vídeo · uso pessoal · respeite os direitos autorais</div>',
    unsafe_allow_html=True,
)
