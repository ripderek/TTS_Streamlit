import streamlit as st
import requests
import base64


PrimeraFuncion = "https://oqj2q7ygtb.execute-api.us-east-1.amazonaws.com/default/prueba3"
SegundaFucion = "https://zz5vifuk78.execute-api.us-east-1.amazonaws.com/default/prueba4"

st.set_page_config(layout="centered")
st.markdown("<h1 style='text-align: center;'> Streamlit + Amazon Transcribe + Amazon Polly</h1>", unsafe_allow_html=True)


if "texto" not in st.session_state:
    st.session_state.texto = ""
if "audio_generado" not in st.session_state:
    st.session_state.audio_generado = None

uploaded_audio = st.file_uploader("Subir arhivo", type=["wav", "mp3", "ogg","m4a","aac"])

if uploaded_audio:
    st.audio(uploaded_audio, format="audio/wav")
    
    if st.button("De audio a texto"):
        try:
            with st.spinner("Cargando"):
                audio_bytes = uploaded_audio.read()
                audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

                response = requests.post(
                    PrimeraFuncion,
                    json={"body": audio_b64},  
                    headers={"Content-Type": "application/json"}
                )

                if response.status_code == 200:
                    data = response.json()
                    st.session_state.texto = data.get("texto", "")
                    st.success(f"{data.get('mensaje', 'Texto completo')}")
                else:
                    st.error(f"Error {response.status_code}: {response.text}")

        except Exception as e:
            st.error(f"Error de conexión: {str(e)}")


if st.session_state.texto:
    st.subheader("Texto transcrito:")
    st.session_state.texto = st.text_area("", value=st.session_state.texto, height=200)

    
    if st.button("Texto a audio"):
        try:
            with st.spinner("Cargando"):
                response = requests.post(
                    SegundaFucion,
                    data=st.session_state.texto,  
                    headers={"Content-Type": "text/plain"}
                )

                if response.status_code == 200:
                    data = response.json()
                    audio_b64 = data.get("audio_base64", "")
                    if audio_b64:
                        st.session_state.audio_generado = base64.b64decode(audio_b64)
                        st.success("Audio completo")
                    else:
                        st.error("Error en la API")
                else:
                    st.error(f"Error {response.status_code}: {response.text}")

        except Exception as e:
            st.error(f"Error de conexión: {str(e)}")


if st.session_state.audio_generado:
    st.subheader("TTS:")
    st.audio(st.session_state.audio_generado, format="audio/mp3")
