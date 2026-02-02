# DataBursatil MCP Server

Servidor MCP para acceder a la API de [DataBursatil](https://databursatil.com), que proporciona datos del mercado bursátil mexicano (BMV, BIVA).

## Requisitos

- Python 3.10 o superior
- [uv](https://docs.astral.sh/uv/) (recomendado) o pip
- Token de API de DataBursatil (obtenerlo en [databursatil.com](https://databursatil.com))

## Instalacion

### Con uv (recomendado)

```bash
# Clonar o descargar el proyecto
cd databursatil-mcp

# Instalar dependencias
uv sync
```

### Con pip

```bash
cd databursatil-mcp
pip install -e .
```

## Configuracion

El servidor requiere un token de autenticacion de DataBursatil. Configura la variable de entorno `DATABURSATIL_TOKEN`:

```bash
# Linux/macOS
export DATABURSATIL_TOKEN="tu_token_de_30_caracteres"

# Windows (PowerShell)
$env:DATABURSATIL_TOKEN = "tu_token_de_30_caracteres"

# Windows (CMD)
set DATABURSATIL_TOKEN=tu_token_de_30_caracteres
```

### Configuracion en Claude

Agrega la siguiente configuracion a tu archivo `claude_desktop_config.json`:




### Configuracion en Claude Code

```json
{
  "mcpServers": {
    "databursatil": {
      "command": "uv",
      "args": ["--directory", "/ruta/a/databursatil-mcp", "run", "databursatil-mcp"],
      "env": {
        "DATABURSATIL_TOKEN": "tu_token_aqui"
      }
    }
  }
}
```

## Herramientas Disponibles

### 1. `get_emisoras`
Obtiene informacion general de emisoras y sus series.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `letra` | string | No | Filtrar por letra inicial o palabra |
| `mercado` | string | No | "local", "global" o ambos |

**Ejemplo de uso:**
```
"Dame las emisoras que empiecen con A"
"Lista todas las emisoras del mercado global"
```

### 2. `get_intradia`
Obtiene cotizaciones intradia durante horario bursatil.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `emisora_serie` | string | Si | Hasta 10 emisoras. Ej: "AMXL*,FEMSAUBD" |
| `bolsa` | string | Si | "BMV" o "BIVA" |
| `intervalo` | string | Si | "1m", "5m" o "1h" |
| `inicio` | string | Si | Fecha YYYY-MM-DD |
| `final` | string | Si | Fecha YYYY-MM-DD |

**Ejemplo de uso:**
```
"Dame los precios intradia de AMXL* en intervalos de 5 minutos para hoy"
```

### 3. `get_cotizaciones`
Obtiene precios actuales de emisoras.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `emisora_serie` | string | Si | Hasta 50 emisoras |
| `concepto` | string | Si | u,p,a,x,n,c,m,v,o,i (ver tabla abajo) |
| `bolsa` | string | Si | "BMV", "BIVA" o ambas |

**Conceptos disponibles:**
| Codigo | Descripcion |
|--------|-------------|
| u | Ultimo precio |
| p | Precio promedio ponderado |
| a | Precio anterior |
| x | Precio maximo |
| n | Precio minimo |
| c | Variacion porcentual |
| m | Variacion en pesos |
| v | Volumen |
| o | Operaciones |
| i | Importe acumulado |

**Ejemplo de uso:**
```
"Cual es el precio actual de AMXL* y FEMSAUBD?"
"Dame el volumen y variacion porcentual de GFNORTEO"
```

### 4. `get_top`
Obtiene ranking de emisoras por diferentes criterios.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `variables` | string | Si | "suben", "bajan", "importe", "volumen", "operaciones" |
| `bolsa` | string | Si | "BMV" o "BIVA" (solo una) |
| `cantidad` | int | Si | 1-50 |
| `mercado` | string | Si | "local" o "global" |
| `inicio` | string | Si | Fecha YYYY-MM-DD |
| `final` | string | Si | Fecha YYYY-MM-DD |

**Ejemplo de uso:**
```
"Cuales son las 10 acciones que mas suben hoy en la BMV?"
"Top 5 emisoras con mayor volumen esta semana"
```

### 5. `get_historicos`
Obtiene precios historicos de cierre.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `emisora_serie` | string | Si | Una sola emisora |
| `inicio` | string | Si | Fecha YYYY-MM-DD |
| `final` | string | Si | Fecha YYYY-MM-DD |

**Ejemplo de uso:**
```
"Dame el historico de precios de AMXL* del ultimo mes"
"Precios de cierre de BIMBOA del 2024"
```

### 6. `get_financieros`
Obtiene estados financieros de emisoras.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `emisora` | string | Si | Ticker SIN serie. Ej: "AMXL" |
| `periodo` | string | Si | Formato "1T_2025" (trimestre_anio) |
| `financieros` | string | Si | "posicion", "flujos", "resultado_trimestre", "resultado_acumulado" |

**Ejemplo de uso:**
```
"Dame el balance general de FEMSA del primer trimestre 2025"
"Resultados trimestrales de AMXL en 4T 2024"
```

### 7. `get_indices`
Obtiene precios de indices bursatiles.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `ticker` | string | No | Filtrar por indice. Ej: "IPC", "DJI" |

**Ejemplo de uso:**
```
"Como esta el IPC hoy?"
"Dame todos los indices bursatiles"
```

### 8. `get_tasas`
Obtiene tasas del mercado de dinero mexicano.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `ticker` | string | No | Filtrar por tasa. Ej: "TIIE28" |

**Ejemplo de uso:**
```
"Cual es la TIIE a 28 dias?"
"Muestra todas las tasas de referencia"
```

### 9. `get_divisas`
Obtiene tipos de cambio de divisas.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `ticker` | string | No | Par de divisas. Ej: "USDMXN" |

**Ejemplo de uso:**
```
"A cuanto esta el dolar?"
"Tipo de cambio euro peso"
```

### 10. `get_commodities`
Obtiene precios de commodities.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `ticker` | string | No | Commodity. Ej: "WTI", "GOLD" |

**Ejemplo de uso:**
```
"Precio del petroleo WTI"
"Como esta el oro hoy?"
```

### 11. `get_noticias`
Obtiene noticias de negocios y economia.

Sin parametros requeridos.

**Ejemplo de uso:**
```
"Cuales son las ultimas noticias financieras?"
```

### 12. `get_cables`
Obtiene cables de noticias de emisoras mexicanas.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `categorias` | string | No | "boletines", "top", "valuaciones", "flash", "generales" |

**Ejemplo de uso:**
```
"Dame los boletines de emisoras de hoy"
"Noticias flash del mercado"
```

### 13. `get_descargas`
Descarga hechos de fin de dia o valuaciones.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `archivo` | string | Si | "hechos" o "guber" |
| `fecha` | string | Si | Fecha YYYY-MM-DD (dias habiles) |

**Ejemplo de uso:**
```
"Descarga los hechos del viernes pasado"
"Valuaciones gubernamentales del 15 de enero"
```

### 14. `get_hechos`
Obtiene operaciones individuales filtradas.

| Parametro | Tipo | Requerido | Descripcion |
|-----------|------|-----------|-------------|
| `emisora_serie` | string | Si | Hasta 10 emisoras |
| `fecha` | string | Si | Fecha YYYY-MM-DD |
| `horai` | string | Si | Hora inicio HH:MM |
| `horaf` | string | Si | Hora fin HH:MM |

**Ejemplo de uso:**
```
"Dame las operaciones de AMXL* de hoy entre 9:00 y 11:00"
```

### 15. `get_creditos`
Muestra creditos disponibles del token.

Sin parametros requeridos.

**Ejemplo de uso:**
```
"Cuantos creditos me quedan?"
```

## Desarrollo

### Probar el servidor localmente

```bash
# Con el inspector de MCP
uv run mcp dev src/databursatil_mcp/server.py

# Ejecutar directamente
uv run databursatil-mcp
```


## Errores Comunes

| Error | Causa | Solucion |
|-------|-------|----------|
| "Token no configurado" | Variable de entorno no establecida | Configura `DATABURSATIL_TOKEN` |
| "Token invalido o expirado" | Token incorrecto | Verifica tu token en databursatil.com |
| "Creditos agotados" | Sin creditos disponibles | Espera al dia 1 del mes |
| "Parametros invalidos" | Formato incorrecto | Revisa el formato de fechas y parametros |

## Licencia

MIT

## Enlaces

- [DataBursatil](https://databursatil.com)
- [Documentacion de la API](https://databursatil.com/docs.html)