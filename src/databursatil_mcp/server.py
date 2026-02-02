"""
DataBursatil MCP Server

MCP server that exposes the DataBursatil API to query data
from the Mexican stock market (BMV, BIVA).
"""

import os
from mcp.server.fastmcp import FastMCP
import httpx

# Configuration
API_BASE = "https://api.databursatil.com/v2"
TOKEN = os.environ.get("DATABURSATIL_TOKEN")

# Initialize MCP server
mcp = FastMCP("databursatil")


async def make_request(endpoint: str, params: dict | None = None) -> dict | list | str:
    """
    Makes a request to the DataBursatil API.

    Args:
        endpoint: API endpoint (without base URL)
        params: Additional parameters for the request

    Returns:
        API response or descriptive error message
    """
    if not TOKEN:
        return {"error": "Token not configured. Set the DATABURSATIL_TOKEN environment variable."}

    if params is None:
        params = {}
    params["token"] = TOKEN

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{API_BASE}/{endpoint}",
                params=params,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            status = e.response.status_code
            if status == 401:
                return {"error": "Invalid or expired token. Verify your DataBursatil token."}
            elif status == 403:
                return {"error": "Access denied. Only GET requests are allowed."}
            elif status == 429:
                return {"error": "Credits exhausted. Credits are renewed on the 1st of each month."}
            elif status == 400:
                try:
                    error_detail = e.response.json()
                    return {"error": f"Invalid parameters: {error_detail}"}
                except Exception:
                    return {"error": "Invalid parameters in the request."}
            return {"error": f"API error (HTTP {status})"}
        except httpx.RequestError as e:
            return {"error": f"Connection error: {str(e)}"}


# =============================================================================
# MCP TOOLS
# =============================================================================

@mcp.tool()
async def get_emisoras(
    letra: str | None = None,
    mercado: str | None = None
) -> dict | list:
    """
    Obtiene información general de emisoras y sus series del mercado mexicano.

    Retorna datos como ticker, serie, nombre de empresa, ISIN, tipo de valor,
    acciones en circulación y detalles de dividendos.

    Args:
        letra: Filtrar por letra inicial o palabra (ej: "A", "AMXL")
        mercado: Filtrar por mercado: "local", "global" o ambos separados por coma
    """
    params = {}
    if letra:
        params["letra"] = letra
    if mercado:
        params["mercado"] = mercado
    return await make_request("emisoras", params)


@mcp.tool()
async def get_intradia(
    emisora_serie: str,
    bolsa: str,
    intervalo: str,
    inicio: str,
    final: str
) -> dict | list:
    """
    Obtiene cotizaciones intradía durante el horario bursátil.

    Proporciona precios con marca de tiempo para intervalos específicos.

    Args:
        emisora_serie: Emisoras con serie separadas por coma (máx 10). Ej: "AMXL*,FEMSAUBD"
        bolsa: Bolsa de valores: "BMV" o "BIVA"
        intervalo: Intervalo de tiempo: "1m" (1 minuto), "5m" (5 minutos), "1h" (1 hora)
        inicio: Fecha de inicio en formato YYYY-MM-DD
        final: Fecha final en formato YYYY-MM-DD
    """
    params = {
        "emisora_serie": emisora_serie,
        "bolsa": bolsa,
        "intervalo": intervalo,
        "inicio": inicio,
        "final": final
    }
    return await make_request("intradia", params)


@mcp.tool()
async def get_cotizaciones(
    emisora_serie: str,
    concepto: str,
    bolsa: str
) -> dict | list:
    """
    Obtiene los precios actuales de las emisoras solicitadas.

    Permite consultar múltiples conceptos de precio para varias emisoras.

    Args:
        emisora_serie: Emisoras con serie separadas por coma (máx 50). Ej: "AMXL*,FEMSAUBD,GABORB"
        concepto: Conceptos de precio separados por coma:
            - u: último precio
            - p: precio promedio ponderado
            - a: precio anterior
            - x: precio máximo
            - n: precio mínimo
            - c: variación porcentual
            - m: variación en pesos
            - v: volumen
            - o: operaciones
            - i: importe acumulado
        bolsa: Bolsa de valores: "BMV", "BIVA" o ambas separadas por coma
    """
    params = {
        "emisora_serie": emisora_serie,
        "concepto": concepto,
        "bolsa": bolsa
    }
    return await make_request("cotizaciones", params)


@mcp.tool()
async def get_top(
    variables: str,
    bolsa: str,
    cantidad: int,
    mercado: str,
    inicio: str,
    final: str
) -> dict | list:
    """
    Obtiene el ranking de emisoras por diferentes criterios.

    Permite consultar las emisoras que más suben, bajan, o tienen mayor volumen/importe.

    Args:
        variables: Criterios de ranking separados por coma:
            - suben: mayores ganancias
            - bajan: mayores pérdidas
            - importe: mayor importe operado
            - volumen: mayor volumen operado
            - operaciones: mayor número de operaciones
        bolsa: Bolsa de valores: "BMV" o "BIVA" (solo una)
        cantidad: Número de emisoras a retornar (1-50)
        mercado: Tipo de mercado: "local" o "global"
        inicio: Fecha de inicio en formato YYYY-MM-DD
        final: Fecha final en formato YYYY-MM-DD
    """
    params = {
        "variables": variables,
        "bolsa": bolsa,
        "cantidad": cantidad,
        "mercado": mercado,
        "inicio": inicio,
        "final": final
    }
    return await make_request("top", params)


@mcp.tool()
async def get_historicos(
    emisora_serie: str,
    inicio: str,
    final: str
) -> dict | list:
    """
    Obtiene los precios históricos de cierre de una emisora.

    Retorna precios de cierre diarios e importes operados.

    Args:
        emisora_serie: Una sola emisora con serie. Ej: "AMXL*"
        inicio: Fecha de inicio en formato YYYY-MM-DD
        final: Fecha final en formato YYYY-MM-DD
    """
    params = {
        "emisora_serie": emisora_serie,
        "inicio": inicio,
        "final": final
    }
    return await make_request("historicos", params)


@mcp.tool()
async def get_financieros(
    emisora: str,
    periodo: str,
    financieros: str
) -> dict | list:
    """
    Obtiene los estados financieros de una emisora.

    Proporciona información financiera por período trimestral.

    Args:
        emisora: Ticker de la emisora SIN serie. Ej: "AMXL", "FEMSA"
        periodo: Período en formato trimestre_año. Ej: "1T_2025", "4T_2024"
        financieros: Tipo de estado financiero:
            - posicion: balance general
            - flujos: flujo de efectivo
            - resultado_trimestre: resultados del trimestre
            - resultado_acumulado: resultados acumulados
    """
    params = {
        "emisora": emisora,
        "periodo": periodo,
        "financieros": financieros
    }
    return await make_request("financieros", params)


@mcp.tool()
async def get_indices(
    ticker: str | None = None
) -> dict | list:
    """
    Obtiene los precios de los principales índices bursátiles.

    Incluye IPC, Dow Jones, S&P 500, Nasdaq, y otros índices relevantes.

    Args:
        ticker: Filtrar por índice específico. Ej: "IPC", "DJI", "SPX"
    """
    params = {}
    if ticker:
        params["ticker"] = ticker
    return await make_request("indices", params)


@mcp.tool()
async def get_tasas(
    ticker: str | None = None
) -> dict | list:
    """
    Obtiene las tasas del mercado de dinero mexicano.

    Incluye TIIE, Cetes, tasas de fondeo y otras tasas de referencia.

    Args:
        ticker: Filtrar por tipo de tasa específica. Ej: "TIIE28", "CETES28"
    """
    params = {}
    if ticker:
        params["ticker"] = ticker
    return await make_request("tasas", params)


@mcp.tool()
async def get_divisas(
    ticker: str | None = None
) -> dict | list:
    """
    Obtiene los tipos de cambio de las principales divisas.

    Incluye USD/MXN, EUR/MXN, y otros pares de divisas importantes.

    Args:
        ticker: Filtrar por par de divisas. Ej: "USDMXN", "EURMXN"
    """
    params = {}
    if ticker:
        params["ticker"] = ticker
    return await make_request("divisas", params)


@mcp.tool()
async def get_commodities(
    ticker: str | None = None
) -> dict | list:
    """
    Obtiene los precios de los principales commodities.

    Incluye petróleo, oro, plata, gas natural y otros commodities.

    Args:
        ticker: Filtrar por commodity específico. Ej: "WTI", "GOLD", "SILVER"
    """
    params = {}
    if ticker:
        params["ticker"] = ticker
    return await make_request("commodities", params)


@mcp.tool()
async def get_noticias() -> dict | list:
    """
    Obtiene las principales noticias de negocios y economía.

    Retorna titulares, contenido y fuente de las noticias más recientes.
    """
    return await make_request("noticias")


@mcp.tool()
async def get_cables(
    categorias: str | None = None
) -> dict | list:
    """
    Obtiene cables de noticias de emisoras mexicanas y actualizaciones económicas.

    Proporciona información relevante del mercado por categoría.

    Args:
        categorias: Filtrar por categoría:
            - boletines: boletines oficiales
            - top: noticias destacadas
            - valuaciones: valuaciones de mercado
            - flash: noticias flash
            - generales: noticias generales
    """
    params = {}
    if categorias:
        params["categorias"] = categorias
    return await make_request("cables", params)


@mcp.tool()
async def get_descargas(
    archivo: str,
    fecha: str
) -> dict | str:
    """
    Descarga hechos de fin de día o valuaciones del mercado de dinero.

    Proporciona archivos CSV con datos de cierre o valuaciones gubernamentales.

    Args:
        archivo: Tipo de archivo:
            - hechos: hechos de fin de día
            - guber: valuaciones gubernamentales
        fecha: Fecha en formato YYYY-MM-DD (solo días hábiles)
    """
    params = {
        "archivo": archivo,
        "fecha": fecha
    }
    return await make_request("descargas", params)


@mcp.tool()
async def get_hechos(
    emisora_serie: str,
    fecha: str,
    horai: str,
    horaf: str
) -> dict | list:
    """
    Obtiene operaciones individuales (hechos) filtrados por emisora, fecha y hora.

    Proporciona detalles de cada transacción incluyendo precio, volumen,
    comprador, vendedor y términos de liquidación.

    Args:
        emisora_serie: Emisoras con serie separadas por coma (máx 10). Ej: "AMXL*,FEMSAUBD"
        fecha: Fecha específica en formato YYYY-MM-DD
        horai: Hora de inicio en formato HH:MM. Ej: "09:00"
        horaf: Hora final en formato HH:MM. Ej: "15:00"
    """
    params = {
        "emisora_serie": emisora_serie,
        "fecha": fecha,
        "horai": horai,
        "horaf": horaf
    }
    return await make_request("hechos", params)


@mcp.tool()
async def get_creditos() -> dict:
    """
    Muestra los créditos disponibles para el token actual.

    Cada usuario recibe 200,000 créditos mensuales que se consumen
    por kilobyte de datos transmitidos. Los créditos se renuevan
    el día 1 de cada mes a las 00:01 hora de la Ciudad de México.
    """
    return await make_request("creditos")


def main():
    """Main entry point for the MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
