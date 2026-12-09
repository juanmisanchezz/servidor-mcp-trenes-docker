# Servidor MCP de trenes suizos en la nube con Docker

Proyecto 16 del máster de AI Engineering de thePower

En el proyecto 15 hice un servidor MCP con una herramienta, `proximos_trenes`, que busca los 3 próximos trenes entre dos estaciones de Suiza con la API pública de https://transport.opendata.ch. Funcionaba en mi Mac por STDIO, conectado a Claude Code. En este proyecto lo he metido en un contenedor Docker y lo he desplegado en Render para que se pueda usar desde internet

## Qué he cambiado en el servidor

- `server.py` arranca por HTTP si la variable de entorno `MCP_TRANSPORT` vale `http`, y por STDIO si no existe. Así el mismo código sirve en local con Claude Code y en la nube
- El puerto sale de la variable `PORT` (8000 si no está). Render pone su propio puerto en esa variable, y el servidor escucha en `0.0.0.0` para que se le pueda llamar desde fuera del contenedor
- He añadido la ruta `/salud`, que responde `{"estado": "ok", ...}`. Sirve para comprobar desde el navegador que el servidor está vivo, y Render la usa como health check

## El Dockerfile

He seguido las buenas prácticas de la clase:

- Imagen `python:3.12-slim`, pequeña y con solo lo necesario
- Primero copio `requirements.txt` e instalo las dependencias, y después copio el código. Si las dependencias no cambian, Docker reutiliza esa capa y el build tarda segundos
- `ENV MCP_TRANSPORT=http PORT=8000`, porque en la nube el servidor tiene que hablar por HTTP
- `EXPOSE 8000` solo documenta el puerto. El que se abre de verdad lo decide Render
- El contenedor no corre como root: creo el usuario `app` y arranco con él
- El `.dockerignore` deja fuera el `.venv`, el `.git`, las capturas y el README
- El servidor no usa ninguna clave, así que no hay secretos que proteger dentro de la imagen

El `requirements.txt` lo saqué del `uv.lock` con `uv export`, para que en el contenedor se instalen exactamente las mismas versiones que en mi Mac

## Probarlo en local

```
uv sync
MCP_TRANSPORT=http uv run server.py
```

Y en el navegador, `http://localhost:8000/salud`

## Despliegue en Render

Elegí Render en vez de AWS porque tiene plan gratis y no hay que montar red, roles ni balanceador. Creé un Web Service desde este repo de GitHub, con lenguaje Docker, región Frankfurt, plan Free y `/salud` como health check. Render construyó la imagen con el Dockerfile en 38 segundos y el servicio quedó en Live

![Deploy en Render en Live](capturas/01-render-deploy-live.png)

La app funcionando online, con su URL:

![La ruta /salud respondiendo en Render](capturas/02-salud-online.png)

En los logs se ve el health check de Render llamando a `/salud` cada 5 segundos y el servidor respondiendo 200 OK desde dentro del contenedor:

![Logs del servidor en Render](capturas/03-render-logs-health-check.png)

## Apagado

Al terminar borré el Web Service en Render. El proyecto queda vacío (Services 0) y la URL ya no responde, así que no queda nada encendido

![Render sin servicios después de borrarlo](capturas/04-render-servicio-borrado.png)

## Lo que aprendí

Lo que más me costó entender es que el mismo servidor necesita dos formas de hablar: STDIO cuando lo arranca Claude Code en mi Mac y HTTP cuando vive en la nube. Con una sola variable de entorno se elige una u otra sin tocar el código. También que el plan gratis de Render apaga el servicio cuando nadie lo usa, y la primera petición después tarda unos 50 segundos en despertarlo
