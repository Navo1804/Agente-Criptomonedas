# Agente Criptomonedas 🤖📈

Bot personal de monitoreo de cartera cripto (estrategia DCA) que corre de forma automática, analiza tus posiciones con estructura de mercado (SMC), genera un archivo cifrado para el dashboard y un PDF de respaldo y los envía por Telegram.

## ¿Qué hace?

1. Descarga el historial diario completo de cada par desde la API pública de Binance (sin necesidad de API key).
2. Analiza la estructura de mercado (Smart Money Concepts): tendencia, BOS/ChoCh, liquidez y Order Blocks.
3. Calcula el estado real de tu inversión por par (invertido, valor actual, ganancia/pérdida, días estimados de recuperación si estás en pérdida).
4. Genera un análisis narrativo con IA (Gemini, con respaldo automático en Groq si Gemini falla) tanto por par como un informe ejecutivo general comparado con la corrida anterior.
5. Arma un PDF con portada, tablas, gráficos y el análisis de IA.
6. Envía un dashboard cifrado y el PDF protegido por Telegram.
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

### Visor de GitHub Pages

Publica únicamente la carpeta `docs` en Pages desde la rama principal. En Settings → Pages selecciona Deploy from a branch, main y /docs. El botón de Telegram usa la URL pública del visor, que debe coincidir con la configurada en main.py. Mantén docs libre de datos personales. Si cambias el JavaScript incrustado, actualiza su hash SHA-256 en la política CSP.

En Telegram guarda `informe.enc` en Archivos y abre el enlace en Safari. Selecciona el adjunto e introduce la contraseña del PDF. También se admite el antiguo dashboard.html cifrado como archivo de entrada. El navegador descifra en memoria con Web Crypto. El visor no carga recursos externos ni envía los datos. Comprueba la dirección antes de introducir la contraseña y protege el acceso al repositorio, porque los cambios publicados afectan al visor. Conserva el PDF como respaldo. No compartas los adjuntos ni las claves.

En **Monedas** puedes elegir un activo o tocarlo en la distribución. El gráfico alterna entre el valor de la posición, el precio registrado y el resultado acumulado en porcentaje respecto al coste. La conclusión del período compara los extremos temporales. Los lotes y el comentario del PDF pertenecen exclusivamente al último registro de los nuevos informes. Los adjuntos anteriores permiten consultar los valores históricos que contienen.

Los filtros abarcan 7, 30, 90 o 365 días hacia atrás desde el registro seleccionado. El gráfico conecta las observaciones disponibles. Los cambios de valor pueden reflejar aportes o diferencias de cobertura. El resumen de IA corresponde a la última ejecución. El botón Ocultar tapa importes, pero deja visible la forma del gráfico. Usa Bloquear para cerrar el informe.

El archivo informe.enc lleva el historial de valores y la distribución por activo cifrados con AES-GCM. La página docs/index.html por sí sola no contiene datos. Las pruebas locales se ejecutan con `python3 -m unittest test_dashboard`.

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
├── dashboard.py
├── docs/index.html
├── test_dashboard.py
├── privacidad.py
└── privado/                      # datos y claves locales
```

## Aviso

Este bot es una herramienta de seguimiento personal. El análisis técnico (SMC) y el análisis generado por IA son referencias informativas basadas en datos históricos, **no constituyen asesoría financiera**.

## Registro local de movimientos

En macOS abre **Mi cartera.command** desde Finder o ejecuta `venv/bin/python3 administrador.py`. Usa la fecha de la operación realizada, el par completo, las unidades del activo y el precio por unidad en USDT. Selecciona una posición para copiar el par al formulario. Revisa el saldo y confirma solo una vez.

La primera modificación conserva las posiciones originales como saldo inicial y añade un libro de movimientos en cartera.enc. Registra solo cambios que todavía no figuren en ese saldo. Las fechas se procesan en orden cronológico y, dentro del mismo día, en orden de ingreso. El botón de deshacer elimina la última entrada agregada. Se crea una copia cifrada en privado/respaldos antes de cada cambio.

El método de coste medio reduce proporcionalmente los lotes en ventas parciales. Las cantidades de los lotes del próximo informe son remanentes. El precio de venta queda en el libro. No se contabilizan efectivo, comisiones ni resultados realizados. Los informes previos permanecen iguales. Si se cierran todas las posiciones, el generador semanal no tendrá posiciones que informar. Para leer la cartera actualizada se necesita el nuevo registro.py con main.py.
