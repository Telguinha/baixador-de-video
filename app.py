"""
Baixador de Vídeo — versão Web (Streamlit)
--------------------------------------------
Cole vários links (um por linha) e baixe todos de uma vez.
Feito para rodar localmente OU hospedado no Streamlit Community Cloud.
"""

import os
import zipfile
import tempfile
import streamlit as st
import yt_dlp

st.set_page_config(page_title="Baixador de Vídeo", page_icon="⬇️", layout="centered")

st.title("⬇️ Baixador de Vídeo")
st.caption("Cole os links (um por linha) — Instagram, TikTok, YouTube, Twitter/X e outros.")
st.warning(
    "Use apenas para baixar conteúdo próprio ou que você tem autorização de usar. "
    "Baixar conteúdo de terceiros sem permissão pode violar direitos autorais."
)

links_texto = st.text_area(
    "Links (um por linha):",
    height=180,
    placeholder="https://www.instagram.com/reel/xxxxxx/\nhttps://www.instagram.com/p/xxxxxx/",
)

qualidade = st.selectbox(
    "Qualidade:",
    ["Melhor disponível", "Rápida (menor arquivo)"],
    index=0,
)

iniciar = st.button("Baixar vídeos", type="primary")


def baixar_todos(links, pasta_destino, qualidade_escolhida):
    formato = "bestvideo+bestaudio/best" if qualidade_escolhida == "Melhor disponível" else "best[height<=480]"
    opcoes = {
        "outtmpl": os.path.join(pasta_destino, "%(title).80s.%(ext)s"),
        "format": formato,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }

    resultados = []
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        for link in links:
            link = link.strip()
            if not link:
                continue
            try:
                info = ydl.extract_info(link, download=True)
                resultados.append((link, info.get("title", "vídeo"), True, None))
            except Exception as e:
                resultados.append((link, None, False, str(e)))
    return resultados


if iniciar:
    links = [l for l in links_texto.splitlines() if l.strip()]
    if not links:
        st.error("Cole pelo menos um link.")
    else:
        with st.spinner(f"Baixando {len(links)} vídeo(s)..."):
            with tempfile.TemporaryDirectory() as pasta_tmp:
                resultados = baixar_todos(links, pasta_tmp, qualidade)

                sucesso = [r for r in resultados if r[2]]
                falha = [r for r in resultados if not r[2]]

                st.success(f"{len(sucesso)} de {len(links)} vídeo(s) baixado(s) com sucesso.")

                for link, titulo, ok, erro in resultados:
                    if ok:
                        st.write(f"✅ {titulo}")
                    else:
                        st.write(f"❌ {link} — {erro}")

                if sucesso:
                    caminho_zip = os.path.join(pasta_tmp, "videos.zip")
                    with zipfile.ZipFile(caminho_zip, "w") as zipf:
                        for arquivo in os.listdir(pasta_tmp):
                            if arquivo != "videos.zip":
                                zipf.write(os.path.join(pasta_tmp, arquivo), arcname=arquivo)

                    with open(caminho_zip, "rb") as f:
                        st.download_button(
                            "📦 Baixar todos (.zip)",
                            data=f.read(),
                            file_name="videos.zip",
                            mime="application/zip",
                        )
