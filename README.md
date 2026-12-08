# Cuestionario de materiales peligrosos

Aplicación en Python y Flask basada en el Banco de Preguntas 2025. Cada intento toma 20 preguntas distintas de las 269 que tienen una opción resaltada en amarillo. Mezcla las opciones y muestra la corrección al responder, además del puntaje final y el repaso de errores. Hay 51 preguntas con gráficos ampliables.

El archivo `questions.json` conserva la página de origen y los índices de respuesta, que empiezan en cero. La pregunta 99, en la página 18, se conserva en el archivo y queda fuera del sorteo porque carece de resaltado. Las opciones que dependían del orden se reformularon para poder mezclarlas.

## Ejecutar en local

Con Python 3.11 o posterior:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

En PowerShell, activa el entorno con `.venv\Scripts\Activate.ps1`. Abre http://localhost:3000.

## Publicar en Render con el plan Free

1. Sube el contenido de este directorio a un repositorio de GitHub.
2. En el panel de Render, elige **New → Blueprint** y conecta ese repositorio. El archivo `render.yaml` configura el plan Free, el arranque y la clave de sesión.
3. Aplica el Blueprint y abre la URL que asigne Render.

Render suspende los servicios gratuitos después de 15 minutos sin tráfico. La primera visita después de la suspensión puede tardar en arrancar.

## Publicar en Railway

Importa el repositorio en Railway y genera un dominio desde **Settings → Networking**. Si Railway pide un comando de inicio, usa `gunicorn --no-control-socket --bind 0.0.0.0:$PORT app:app`. Define una variable `SECRET_KEY` persistente con un valor aleatorio largo para que los reinicios conserven los intentos en curso. Revisa los límites y precios vigentes de Railway antes de elegirlo.
# Cuestionario
# Cuestionario
