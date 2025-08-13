import boto3
import base64
import json
import time
import urllib.request
from datetime import datetime

s3 = boto3.client("s3")
transcribe = boto3.client("transcribe")

def lambda_handler(event, context):
    try:
        # Obtener el audio decodificar y guardar en S3
        audio_bytes = base64.b64decode(event["body"])
        audio_id = f"audio-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.wav"
        bucket_name = "voz1"

        s3.put_object(
            Bucket=bucket_name,
            Key=audio_id,
            Body=audio_bytes,
            ContentType="audio/wav"
        )

        # transcripción
        job_name = f"transcripcion-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
        transcribe.start_transcription_job(
            TranscriptionJobName=job_name,
            Media={"MediaFileUri": f"s3://{bucket_name}/{audio_id}"},
            MediaFormat="wav",
            LanguageCode="es-ES"
        )

        # Esperar que termine la transcripcion
        while True:
            status = transcribe.get_transcription_job(TranscriptionJobName=job_name)
            job_status = status["TranscriptionJob"]["TranscriptionJobStatus"]

            if job_status in ["COMPLETED", "FAILED"]:
                break
            time.sleep(2) #dormir 2 segundos

        if job_status == "FAILED":
            return {
                "statusCode": 500,
                "body": json.dumps({"error": "La transcripción falló"})
            }

        # Descargar y leer el archivo de transcripción usando urllib
        transcript_uri = status["TranscriptionJob"]["Transcript"]["TranscriptFileUri"]
        with urllib.request.urlopen(transcript_uri) as response:
            transcript_json = json.loads(response.read())

        texto_transcrito = transcript_json["results"]["transcripts"][0]["transcript"]

        #Enviar el texto
        return {
            "statusCode": 200,
            "body": json.dumps({
                "mensaje": "Transcripción completada",
                "texto": texto_transcrito
            }, ensure_ascii=False)
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }