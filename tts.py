import boto3
import base64
from datetime import datetime
import json

s3 = boto3.client("s3")
polly = boto3.client("polly")

def lambda_handler(event, context):
    try:
        #Se obtiene el texto del body
        texto = event.get("body")
        if not texto:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "No se proporcionó texto"})
            }

        # Generacion de la voz
        response = polly.synthesize_speech(
            Text=texto,
            OutputFormat="mp3",
            VoiceId="Lucia"
        )

        #Leer archivo de audio
        audio_stream = response['AudioStream'].read()

        # Guardar en S3
        audio_id = f"audio-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.mp3"
        bucket_name = "voz22"
        s3.put_object(
            Bucket=bucket_name,
            Key=audio_id,
            Body=audio_stream,
            ContentType="audio/mpeg"
        )

        # Convertir a base 64 para enviar el audio
        audio_base64 = base64.b64encode(audio_stream).decode("utf-8")

        return {
            "statusCode": 200,
            "body": json.dumps({
                "mensaje": "Audio generado",
                "s3_url": f"s3://{bucket_name}/{audio_id}",
                "audio_base64": audio_base64
            })
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }