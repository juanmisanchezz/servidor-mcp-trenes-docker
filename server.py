import logging
import sys
import os
import httpx
from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse

logging.basicConfig(stream = sys.stderr,
                    level = logging.INFO,
                    format="[trenes-suiza] %(levelname)s %(message)s")

mcp = MCPServer("trenes-suiza")

@mcp.tool()
async def proximos_trenes(origen: str, destino: str, hora: str ) -> str:
    """Busca los próximos 3 trenes entre dos estaciones de Suiza y devuelve para cada uno la hora de salida, la vía, la hora de llegada y los transbordos

    origen: estación de salida con su nombre oficial, por ejemplo Küsnacht ZH o Zürich HB
    destino: estación de llegada con su nombre oficial, por ejemplo Wetzikon ZH
    hora: hora desde la que buscar, en formato HH:MM de 24 horas, por ejemplo 05:00
    """
    origen = origen.strip()
    destino = destino.strip()
    if not origen or not destino:
        return ("Error: indica una estación de origen y una de destino,"
        " por ejemplo Küsnacht ZH y Wetzikon ZH")
    if len(hora) != 5 or hora[2] != ":":
        return ("Error: el formato debe de ir con 'HH:MM'")
    logging.info(f"Proximos trenes: {origen}, {destino}, {hora}")
    async with httpx.AsyncClient(timeout=10) as cliente:
        respuesta = await cliente.get("https://transport.opendata.ch/v1/connections",
                                      params={"from": origen, "to": destino, "time": hora, "limit": 3})
    datos = respuesta.json()
    conexiones = datos["connections"]
    if not conexiones:
        return (f"Error: no encuentro trenes de {origen} a {destino} a las {hora}. "
                "Revisa el nombre de las estaciones, por ejemplo Küsnacht ZH o Zürich HB")
    lineas = []
    for conexion in conexiones:
        salida = conexion["from"]["departure"][11:16]
        via = conexion["from"]["platform"]
        llegada = conexion["to"]["arrival"][11:16]
        transbordos = conexion["transfers"]
        lineas.append(f"Sale {salida}, via {via}, llega a las {llegada},  {transbordos} transbordos")

    respuesta_final = "\n".join(lineas)
    return (respuesta_final)
    
@mcp.custom_route("/salud", methods=["GET"])
async def salud(request: Request) -> JSONResponse:
    """Ruta para comprobar desde el navegador (o desde Render) que el servidor está vivo"""
    return JSONResponse({"estado": "ok", "servidor": "trenes-suiza", "tools": ["proximos_trenes"]})

if __name__ == "__main__":
    transporte = os.environ.get("MCP_TRANSPORT", "stdio")
    if transporte == "http":
        puerto = int(os.environ.get("PORT", "8000"))
        logging.info(f"arrancando por HTTP en el puerto {puerto}")
        mcp.run("streamable-http", host="0.0.0.0", port=puerto)
    else:
        logging.info("arrancando por STDIO")
        mcp.run()
