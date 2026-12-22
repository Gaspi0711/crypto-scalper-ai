# Crypto Scalper AI

Panel web experimental para análisis de BTCUSDT, ETHUSDT y SOLUSDT en Binance USDⓈ-M Futures.

## Incluye
- Backend FastAPI que consulta datos públicos de Binance.
- Gráfico de velas y EMA 9/20/50.
- RSI, MACD, señal heurística y niveles estimados.
- Actualización automática cada 30 segundos.

## Despliegue en Render
1. Sube todo el contenido de esta carpeta a un repositorio GitHub.
2. En Render, crea un **New Blueprint** y conecta ese repositorio.
3. Render detectará `render.yaml`; confirma la creación del servicio.
4. Abre la URL HTTPS que Render te asigne.

## Desarrollo local
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
Abre http://127.0.0.1:8000

## Aviso
Proyecto educativo. No ejecuta operaciones. No garantiza rentabilidad ni ofrece asesoramiento financiero. Las estimaciones de stop/objetivo son simplificadas. El plan gratuito de Render puede suspender el servicio por inactividad.
