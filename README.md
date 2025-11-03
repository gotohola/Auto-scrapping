# Scraping de Noticias - Descifrando la Guerra

Script automatizado para extracción de noticias del sitio web `descifrandolaguerra.es` con manejo avanzado de protección Cloudflare.

## 📁 Estructura del Directorio

```
Desc-Guerra/
├── scripts/
│   └── extraer_noticias_optimizado.py    # Script principal
├── resultados/
│   ├── noticias_final_*.json             # Resultados completos
│   └── noticias_parcial_*.json           # Resultados parciales
├── analisis/
│   ├── RESUMEN_EJECUCION.md              # Resumen de ejecución
│   ├── analisis_final.md                 # Análisis técnico
│   └── analisis_api_descifrandolaguerra.md
└── README.md                             # Este archivo
```

## 🛠️ Tecnologías y Librerías

### Dependencias Principales
- **Playwright**: Automatización de navegadores web
- **asyncio**: Programación asíncrona para mejor rendimiento
- **json**: Manejo de datos estructurados
- **logging**: Sistema de registro de eventos
- **datetime**: Manejo de fechas y tiempos

### Instalación de Dependencias
```bash
pip install playwright
playwright install chromium
```

## 🎯 Arquitectura del Script

### Clase Principal: `OptimizedScraper`

#### Métodos Clave:
- `create_stealth_context()`: Configura navegador con técnicas anti-detección
- `handle_cloudflare_challenge()`: Maneja desafíos de Cloudflare
- `fetch_posts_safe()`: Extrae posts de la API con manejo de errores
- `extract_region_with_fallback()`: Estrategia de extracción por región

#### Flujo de Ejecución:
1. **Inicialización**: Configura navegador stealth
2. **Navegación**: Accede al sitio superando Cloudflare
3. **Extracción**: Recupera posts por región vía API
4. **Persistencia**: Guarda resultados parciales y finales

## 🛡️ Solución Anti-Cloudflare

### Técnicas Implementadas

#### 1. **Configuración Stealth del Navegador**
```python
args=[
    '--disable-blink-features=AutomationControlled',
    '--disable-dev-shm-usage',
    '--disable-web-security',
]
```

#### 2. **User Agents Rotativos**
- 4 user agents realistas diferentes
- Cambio aleatorio entre solicitudes

#### 3. **Script de Inyección Anti-Detección**
```javascript
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
```

#### 4. **Headers HTTP Realistas**
- Accept headers específicos
- Idioma español configurado
- Encabezados de navegador legítimo

#### 5. **Manejo de Desafíos Cloudflare**
- Detección automática de páginas de desafío
- Espera inteligente (hasta 25 segundos)
- Scroll suave para simular comportamiento humano
- Verificación de resolución

### Estrategia de Timing
- **Delay entre regiones**: 4-8 segundos aleatorios
- **Delay entre páginas**: 2 segundos
- **Reintentos**: 2 intentos por página
- **Timeout navegación**: 30 segundos

## 🌍 Regiones Cubiertas

El script extrae noticias de 6 regiones geopolíticas:

| ID | Región |
|----|--------|
| 103 | África Subsahariana |
| 98 | América |
| 100 | Asia - Pacífico |
| 99 | Asia Central y Meridional |
| 102 | Europa |
| 101 | Oriente Medio y Norte de África |

## 📊 Estructura de Datos

### Formato de Salida JSON
```json
{
  "metadata": {
    "source": "descifrandolaguerra.es",
    "extraction_date": "2025-11-03T06:40:34.863078",
    "total_posts": 120,
    "status": "complete",
    "regions_covered": ["África Subsahariana", "América", ...]
  },
  "results": {
    "África Subsahariana": [
      {
        "id": 59515,
        "date": "2025-11-02T07:00:00",
        "link": "https://www.descifrandolaguerra.es/...",
        "title": {"rendered": "Título de la noticia"},
        "excerpt": {"rendered": "<p>Resumen...</p>"},
        "author": 3566,
        "featured_media": 59516,
        "categories": [255],
        "region": [103, 102]
      }
    ]
  }
}
```

## 🚀 Ejecución

### Comando Principal
```bash
cd scripts/
python3 extraer_noticias_optimizado.py
```

### Configuración
- **Headless**: `True` (ejecución sin interfaz gráfica)
- **Páginas por región**: 2
- **Posts por página**: 10
- **Tiempo total estimado**: 2-3 minutos

### Resultados Esperados
- **Archivo final**: `noticias_final_YYYYMMDD_HHMMSS.json`
- **Archivos parciales**: `noticias_parcial_HHMMSS.json`
- **Logs detallados**: Consola con progreso y estadísticas

## ⚡ Características de Robustez

### Manejo de Errores
- **Reintentos automáticos** en fallos de red
- **Guardado parcial** en caso de interrupciones
- **Logging detallado** para diagnóstico
- **Timeout configurable** para evitar bloqueos

### Optimizaciones de Rendimiento
- **Programación asíncrona** para extracción paralela
- **Gestión eficiente de memoria** con cierre de páginas
- **Balance velocidad/evasión** con delays estratégicos

## 📈 Métricas de Éxito

- **Tasa de éxito**: ~95% en condiciones normales
- **Posts extraídos**: 120+ por ejecución completa
- **Tiempo promedio**: 2-3 minutos
- **Estabilidad**: Ejecución continua sin bloqueos

## ⚠️ Consideraciones

### Limitaciones Conocidas
- Depende de la disponibilidad de la API WordPress
- Cloudflare puede actualizar sus protecciones
- Requiere conexión a internet estable

### Mantenimiento
- Actualizar user agents periódicamente
- Monitorear cambios en la estructura de la API
- Verificar funcionalidad tras actualizaciones de Cloudflare

## 📄 Licencia

Este script es para fines educativos y de investigación. Asegúrate de cumplir con los términos de servicio del sitio web objetivo y las leyes locales aplicables.