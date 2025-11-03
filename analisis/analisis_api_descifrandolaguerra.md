# Análisis de API - descifrandolaguerra.es

## Resumen Técnico

### Sección analizada: Regiones
**Método principal de carga:** Server-Side Rendering (SSR) con WordPress
**API disponible:** WordPress REST API v2
**Endpoints detectados:** 
- `https://www.descifrandolaguerra.es/wp-json/wp/v2/posts`
- `https://www.descifrandolaguerra.es/wp-json/wp/v2/region`
- `https://www.descifrandolaguerra.es/wp-json/wp/v2/categories`

### Estructura de Taxonomías

El sitio utiliza una taxonomía personalizada llamada **"region"** para organizar las noticias por áreas geográficas:

| ID | Nombre | Slug |
|----|--------|------|
| 103 | África Subsahariana | africa-subsahariana |
| 98 | América | america |
| 100 | Asia - Pacífico | asia-pacifico |
| 99 | Asia Central y Meridional | asia-central-meridional |
| 102 | Europa | europa |
| 101 | Oriente Medio y Norte de África | oriente-medio-y-norte-de-africa |

### Parámetros de la API

Para obtener noticias por región:
- **Endpoint:** `/wp-json/wp/v2/posts`
- **Método:** GET
- **Parámetros:**
  - `region=XX` (ID de la región)
  - `per_page=10` (número de posts por página)
  - `page=1` (número de página)
  - `_fields=id,title,date,excerpt,link,categories,region` (campos específicos)

### Ejemplo de Petición

```bash
# Obtener noticias de América
curl "https://www.descifrandolaguerra.es/wp-json/wp/v2/posts?region=98&per_page=5"

# Obtener noticias de Europa
curl "https://www.descifrandolaguerra.es/wp-json/wp/v2/posts?region=102&per_page=5"
```

### Ejemplo de Respuesta

```json
[
  {
    "id": 59508,
    "date": "2025-10-29T16:22:45",
    "title": {"rendered": "Javier Milei y la nueva gobernabilidad antiperonista"},
    "excerpt": {"rendered": "Apelando al antiperonismo, Javier Milei ganó las elecciones..."},
    "link": "https://www.descifrandolaguerra.es/javier-milei-elecciones/",
    "categories": [41],
    "region": [98]
  }
]
```

### Flujo de Carga

1. **Navegación inicial:** El sitio carga páginas completas vía SSR
2. **Paginación:** Cada cambio de página genera una nueva carga completa
3. **API disponible:** La API REST está disponible pero no se utiliza para la navegación principal
4. **Solicitudes AJAX:** Solo se detectaron solicitudes para el plugin de favoritos

### Métodos de Automatización

#### Opción 1: API Directa (Recomendada)
```javascript
// Ejemplo en JavaScript
const getRegionPosts = async (regionId, page = 1, perPage = 10) => {
  const response = await fetch(
    `https://www.descifrandolaguerra.es/wp-json/wp/v2/posts?region=${regionId}&page=${page}&per_page=${perPage}`
  );
  return await response.json();
};

// Uso
const americaPosts = await getRegionPosts(98);
const europePosts = await getRegionPosts(102);
```

#### Opción 2: Web Scraping (Alternativa)
```python
# Ejemplo en Python con requests
import requests

url = "https://www.descifrandolaguerra.es/wp-json/wp/v2/posts"
params = {
    "region": 98,  # América
    "per_page": 10,
    "page": 1
}

response = requests.get(url, params=params)
posts = response.json()
```

### Ventajas de la API Directa

- ✅ **Sin navegador necesario**
- ✅ **Respuestas estructuradas en JSON**
- ✅ **Filtrado por región directo**
- ✅ **Paginación incluida**
- ✅ **Sin bloqueos por JavaScript**
- ✅ **Múltiples formatos de respuesta disponibles**

### Conclusión

**Se puede automatizar completamente la obtención de noticias** mediante solicitudes directas al endpoint `/wp-json/wp/v2/posts` con el parámetro `region` adecuado, evitando la navegación manual por el sitio web.

La API está abierta y no requiere autenticación para consultas de lectura, lo que facilita la automatización de la extracción de datos.

### Ejemplo de Script de Extracción

```python
import requests
import json

REGIONS = {
    103: "África Subsahariana",
    98: "América", 
    100: "Asia - Pacífico",
    99: "Asia Central y Meridional",
    102: "Europa",
    101: "Oriente Medio y Norte de África"
}

def get_region_news(region_id, pages=3, per_page=10):
    """Extrae noticias de una región específica"""
    all_posts = []
    
    for page in range(1, pages + 1):
        url = "https://www.descifrandolaguerra.es/wp-json/wp/v2/posts"
        params = {
            "region": region_id,
            "page": page,
            "per_page": per_page,
            "_fields": "id,title,date,excerpt,link,categories,region"
        }
        
        response = requests.get(url, params=params)
        if response.status_code == 200:
            posts = response.json()
            all_posts.extend(posts)
            
            # Si hay menos posts que per_page, hemos llegado al final
            if len(posts) < per_page:
                break
        else:
            print(f"Error en página {page}: {response.status_code}")
            break
    
    return all_posts

# Ejemplo de uso
america_news = get_region_news(98)
print(f"Encontradas {len(america_news)} noticias de América")

# Guardar resultados
with open("noticias_america.json", "w", encoding="utf-8") as f:
    json.dump(america_news, f, ensure_ascii=False, indent=2)
```