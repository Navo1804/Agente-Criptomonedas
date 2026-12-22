# Agente Criptomonedas 🤖📈

Bot personal de monitoreo de cartera cripto (estrategia DCA) que corre de forma automática, analiza tus posiciones con estructura de mercado (SMC), genera un informe en PDF y te lo envía por Telegram.

## ¿Qué hace?

1. Descarga el historial diario completo de cada par desde la API pública de Binance (sin necesidad de API key).
2. Analiza la estructura de mercado (Smart Money Concepts): tendencia, BOS/ChoCh, liquidez y Order Blocks.
3. Calcula el estado real de tu inversión por par (invertido, valor actual, ganancia/pérdida, días estimados de recuperación si estás en pérdida).
4. Genera un análisis narrativo con IA (Gemini, con respaldo automático en Groq si Gemini falla) tanto por par como un informe ejecutivo general comparado con la corrida anterior.
5. Arma un PDF con portada, tablas, gráficos y el análisis de IA.
6. Envía el informe cifrado por Telegram.
7. Guarda un historial persistente en CSV para poder graficar la evolución de la cartera entre corridas.

## Requisitos

- Python 3.10+
- Una cuenta de [Google AI Studio](https://aistudio.google.com/) (API key de Gemini, plan gratuito funciona)
- Una cuenta de [Groq](https://console.groq.com/) (API key gratuita, usada como respaldo si Gemini falla o se satura)
- Un bot de Telegram (token vía [@BotFather](https://t.me/BotFather)) y el ID del chat donde quieres recibir los reportes

## Instalación

```bash
# 1. Clona o copia el proyecto y entra a la carpeta
cd "Agente Criptomonedas"

# 2. Crea y activa un entorno virtual
python3 -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# 3. Instala las dependencias
python3 -m pip install --upgrade pip
python3 -m pip install python-dotenv google-genai requests numpy pandas matplotlib reportlab "pypdf[crypto]>=6,<7"
```

## Configuración

Crea un archivo `.env` en la misma carpeta que `main.py` con este contenido (reemplaza con tus valores reales):

```env
GEMINI_API_KEY=tu_api_key_de_gemini
GROQ_API_KEY=tu_api_key_de_groq
TELEGRAM_TOKEN=tu_token_del_bot
TELEGRAM_CHAT_ID=tu_chat_id
```

> ⚠️ El archivo `.env` nunca debe subirse a GitHub. Ya está excluido en `.gitignore`.

### Privacidad local

La carpeta privado/ se excluye de Git. Esta instalación contiene cartera.enc e historial.enc cifrados con Fernet. Conserva una copia segura de clave.local junto con un respaldo cifrado de los datos. Perder la clave impide recuperarlos. Una copia nueva del repositorio requiere restaurar estos archivos privados.

La contraseña del informe está en privado/clave-pdf.txt. No la compartas por Telegram. Ambos secretos viven en el disco bajo tu cuenta de macOS. Quien pueda leer la carpeta completa podrá descifrar los archivos.

La IA recibe porcentajes redondeados. Telegram recibe una descripción genérica y el PDF cifrado con AES-256. Git puede conservar versiones previas sin cifrar.

## Uso manual

```bash
source venv/bin/activate
python3 main.py
```

El documento requiere la contraseña local.

## Automatización

Los archivos de programación de tareas son locales y se excluyen del repositorio porque pueden contener rutas personales.

## Límites a tener en cuenta

- **Gemini (plan gratuito):** 20 peticiones/día para `gemini-2.5-flash`. Cada corrida hace ~9 llamadas (una por par + el informe ejecutivo), así que 2-3 corridas seguidas en el mismo día agotan la cuota. Se reinicia cada 24 h.
- **Respaldo con Groq:** si Gemini falla (cuota agotada, error 503 por alta demanda, etc.), el bot reintenta automáticamente con Groq (`openai/gpt-oss-120b`) antes de rendirse. Si ambos fallan, el reporte se genera igual con un texto de aviso en vez del análisis de IA — el bot nunca se cae por esto.

## Estructura del proyecto

```
Agente Criptomonedas/
├── main.py
├── .env                          # credenciales (no se sube a git)
├── privacidad.py
└── privado/                      # datos y claves locales
```

## Aviso

Este bot es una herramienta de seguimiento personal. El análisis técnico (SMC) y el análisis generado por IA son referencias informativas basadas en datos históricos, **no constituyen asesoría financiera**.
