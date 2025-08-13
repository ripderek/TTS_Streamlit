import streamlit as st
import requests
from io import BytesIO

# URLs de las dos APIs (Lambda)
API_TRANSCRIBE = "https://tu-api-1.amazonaws.com/default/transcribe"
API_SYNTHESIZE = "https://tu-api-2.amazonaws.com/default/synthesize"

# Configuración de la página
st.set_page_config(layout="wide")
st.markdown("<h1 style='text-align: center;'>🎙️ Transcriptor y Generador de Audio</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center;'>Sube un audio, obtén el texto y luego conviértelo en voz</h3>", unsafe_allow_html=True)

# Inicializamos estado
if "texto" not in st.session_state:
    st.session_state.texto = ""
if "audio_generado" not in st.session_state:
    st.session_state.audio_generado = None

col1, col2 = st.columns([1, 1])

# --- COLUMNA 1: SUBIR AUDIO Y TRANSCRIBIR ---
with col1:
    st.subheader("1️⃣ Subir y transcribir audio")
    uploaded_audio = st.file_uploader("📤 Sube un archivo de audio", type=["mp3", "wav", "ogg"])

    if uploaded_audio:
        st.audio(uploaded_audio, format="audio/mp3")

        if st.button("🔄 Transcribir audio"):
            try:
                with st.spinner("Transcribiendo audio..."):
                    audio_bytes = uploaded_audio.read()
                    response = requests.post(
                        API_TRANSCRIBE,
                        data=audio_bytes,
                        headers={"Content-Type": "application/octet-stream"}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.texto = data.get("texto", "")
                        st.success("✅ Transcripción completada")
                    else:
                        st.error(f"❌ Error en transcripción: {response.text}")

            except Exception as e:
                st.error(f"⚠️ Error al conectar con API: {str(e)}")

# --- COLUMNA 2: EDITAR TEXTO Y GENERAR AUDIO ---
with col2:
    st.subheader("2️⃣ Editar texto y generar audio")
    st.session_state.texto = st.text_area("✏️ Texto transcrito (editable)", value=st.session_state.texto, height=200)

    if st.button("🎤 Generar audio desde texto"):
        if not st.session_state.texto.strip():
            st.warning("⚠️ Escribe o transcribe un texto primero")
        else:
            try:
                with st.spinner("Generando audio..."):
                    response = requests.post(
                        API_SYNTHESIZE,
                        json={"texto": st.session_state.texto},
                        headers={"Content-Type": "application/json"}
                    )

                    if response.status_code == 200:
                        audio_data = response.content
                        st.session_state.audio_generado = audio_data
                        st.success("✅ Audio generado con éxito")
                    else:
                        st.error(f"❌ Error al generar audio: {response.text}")

            except Exception as e:
                st.error(f"⚠️ Error al conectar con API: {str(e)}")

# --- MOSTRAR AUDIO GENERADO ---
if st.session_state.audio_generado:
    st.markdown("---")
    st.subheader("🔊 Reproducir audio generado")
    st.audio(BytesIO(st.session_state.audio_generado), format="audio/mp3")
