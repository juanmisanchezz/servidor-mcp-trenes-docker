# Servidor MCP de trenes suizos

Proyecto 15 del máster de AI Engineering de thePower

Quería que mi agente pudiera mirarme los horarios de tren sin tener que abrir la app de SBB. Este servidor MCP tiene una herramienta, `proximos_trenes`, que busca los 3 próximos trenes entre dos estaciones de Suiza y devuelve la hora de salida, la vía, la hora de llegada y los transbordos. Los datos salen de la API pública y gratuita https://transport.opendata.ch, que no necesita clave

## Cómo funciona

- `server.py` crea el servidor con `MCPServer` y lo arranca por STDIO, que es como Claude Code habla con los servidores locales
- La herramienta se registra con `@mcp.tool()` y su docstring explica qué hace y cómo escribir cada parámetro, porque es lo único que lee el agente para saber cuándo usarla
- Antes de llamar a la API valido las entradas: que origen y destino no estén vacíos y que la hora tenga el formato `HH:MM`. Si algo está mal, la herramienta devuelve un mensaje de error claro en vez de romperse. También aviso si la API no encuentra trenes, que suele ser por un nombre de estación mal escrito
- Los mensajes de log van a stderr con `logging`. En un servidor STDIO no se puede usar `print`, porque stdout es el canal de los mensajes JSON-RPC y lo ensuciaría

## Instalarlo

Con uv:

```
uv sync
```

## Conectarlo a Claude Code

Desde la carpeta del proyecto, con las rutas completas:

```
claude mcp add --scope local trenes-suiza -- /ruta/al/proyecto/.venv/bin/python /ruta/al/proyecto/server.py
claude mcp list
```

Tiene que salir `trenes-suiza ... ✔ Connected`. Después se abre una sesión nueva con `claude` y se le pregunta con normalidad, por ejemplo "¿Qué trenes hay de Küsnacht a Wetzikon a partir de las 5 de la mañana?"

## Probarlo sin agente

Con el cliente JSON-RPC de clase se ve lo que hace Claude Code por debajo (`initialize` y `tools/list`) y aparece la herramienta con sus tres parámetros obligatorios:

```
python cliente_jsonrpc.py server.py list
```

## Resultado

Claude Code decide por su cuenta usar `proximos_trenes` y me devuelve los trenes con la vía:

![Claude Code usando la herramienta proximos_trenes](capturas/agente-usando-la-tool.png)

## Lo siguiente que añadiría

Ahora la herramienta siempre busca los trenes de hoy. El propio agente me avisó de que si le pregunto por mañana no puede saberlo, así que la siguiente mejora sería un parámetro opcional con la fecha
