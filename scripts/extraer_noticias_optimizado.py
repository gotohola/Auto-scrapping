#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script optimizado para extracción robusta con manejo mejorado de Cloudflare
"""

import asyncio
import json
import logging
import random
import time
from datetime import datetime
from playwright.async_api import async_playwright

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# User Agents realistas
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0',
]

REGIONS = {
    103: "África Subsahariana",
    98: "América", 
    100: "Asia - Pacífico",
    99: "Asia Central y Meridional",
    102: "Europa",
    101: "Oriente Medio y Norte de África"
}

class OptimizedScraper:
    """Scraper optimizado con balance entre velocidad y evasión"""
    
    def __init__(self, headless=True):
        self.headless = headless
        self.base_url = "https://www.descifrandolaguerra.es"
        self.api_url = "{}/wp-json/wp/v2/posts".format(self.base_url)
        self.partial_results = {}
        
    def get_random_user_agent(self):
        return random.choice(USER_AGENTS)
    
    async def create_stealth_context(self, playwright):
        """Crear contexto stealth optimizado"""
        browser = await playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor',
                '--disable-background-timer-throttling',
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent=self.get_random_user_agent(),
            extra_http_headers={
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'es-ES,es;q=0.8,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
        )
        
        # Script básico de stealth
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        """)
        
        return browser, context
    
    async def handle_cloudflare_challenge(self, page, max_wait=25):
        """Manejar desafíos de Cloudflare de forma optimizada"""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            current_url = page.url
            
            # Verificar si estamos en un desafío
            if "challenge" in current_url.lower() or "cloudflare" in current_url.lower():
                logger.info("Esperando resolución de Cloudflare...")
                
                # Scroll suave
                await page.evaluate("window.scrollTo(0, 200);")
                
                # Esperar
                await asyncio.sleep(5)
                
                # Verificar si se resolvió
                current_url = page.url
                if "descifrandolaguerra" in current_url and "challenge" not in current_url:
                    logger.info("Cloudflare superado")
                    return True
            else:
                # Sin desafío
                return True
            
            await asyncio.sleep(2)
        
        logger.warning("Timeout en Cloudflare")
        return False
    
    async def safe_navigation(self, page):
        """Navegación segura con manejo de errores"""
        try:
            await page.goto(self.base_url, wait_until='domcontentloaded', timeout=30000)
            
            # Manejar Cloudflare
            cloudflare_ok = await self.handle_cloudflare_challenge(page)
            if not cloudflare_ok:
                return False
            
            # Verificar que estamos en el sitio correcto
            if "descifrandolaguerra" not in page.url:
                return False
            
            return True
            
        except Exception as e:
            logger.error("Error en navegación: {}".format(e))
            return False
    
    async def fetch_posts_safe(self, page, region_id, pages=2, per_page=10):
        """Extraer posts de forma segura"""
        posts = []
        seen_ids = set()
        
        for page_num in range(1, pages + 1):
            logger.info("Página {} - Región {}".format(page_num, REGIONS.get(region_id, 'Desconocida')))
            
            url = "{}?region={}&page={}&per_page={}&_fields=id,title,date,excerpt,link,categories,region,author,featured_media".format(
                self.api_url, region_id, page_num, per_page
            )
            
            for attempt in range(2):  # Solo 2 intentos
                try:
                    response = await page.evaluate("""
                        async (url) => {
                            const response = await fetch(url);
                            if (!response.ok) throw new Error('HTTP ' + response.status);
                            return await response.json();
                        }
                    """, url)
                    
                    if response and isinstance(response, list):
                        # Procesar posts
                        new_posts = []
                        for post in response:
                            if post.get('id') and post['id'] not in seen_ids:
                                seen_ids.add(post['id'])
                                new_posts.append(post)
                        
                        if new_posts:
                            posts.extend(new_posts)
                            logger.info("  +{} posts".format(len(new_posts)))
                        
                        # Si hay menos posts, fin
                        if len(response) < per_page:
                            break
                        
                    break  # Éxito
                    
                except Exception as e:
                    logger.warning("  Intento {} falló: {}".format(attempt + 1, str(e)[:100]))
                    if attempt == 0:
                        await asyncio.sleep(3)
            
            # Delay entre páginas
            await asyncio.sleep(2)
        
        return posts
    
    async def extract_region_with_fallback(self, context, region_id, region_name):
        """Extraer una región con estrategia de fallback"""
        page = await context.new_page()
        
        try:
            # Intentar navegación
            nav_success = await self.safe_navigation(page)
            if not nav_success:
                logger.warning("  ❌ Falló navegación para {}".format(region_name))
                return []
            
            # Extraer posts
            posts = await self.fetch_posts_safe(page, region_id)
            logger.info("  ✅ {}: {} posts".format(region_name, len(posts)))
            
            return posts
            
        except Exception as e:
            logger.error("  💥 Error en {}: {}".format(region_name, e))
            return []
        finally:
            await page.close()
    
    async def run_extraction(self):
        """Ejecutar extracción completa"""
        playwright = await async_playwright().start()
        browser, context = await self.create_stealth_context(playwright)
        
        try:
            results = {}
            
            for region_id, region_name in REGIONS.items():
                logger.info("\n--- {} ---".format(region_name))
                
                posts = await self.extract_region_with_fallback(context, region_id, region_name)
                results[region_name] = posts
                
                # Guardar resultados parciales
                self.partial_results[region_name] = posts
                self.save_partial_results()
                
                # Delay entre regiones
                if region_id != list(REGIONS.keys())[-1]:  # No delay después de la última
                    delay = random.uniform(4, 8)
                    logger.info("Esperando {}s...".format(int(delay)))
                    await asyncio.sleep(delay)
            
            return results
            
        finally:
            await browser.close()
            await playwright.stop()
    
    def save_partial_results(self):
        """Guardar resultados parciales"""
        if self.partial_results:
            total = sum(len(posts) for posts in self.partial_results.values())
            
            data = {
                "metadata": {
                    "source": "descifrandolaguerra.es",
                    "extraction_date": datetime.now().isoformat(),
                    "total_posts": total,
                    "status": "partial",
                    "regions_completed": list(self.partial_results.keys())
                },
                "results": self.partial_results
            }
            
            filename = "noticias_parcial_{}.json".format(datetime.now().strftime("%H%M%S"))
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info("💾 Guardado parcial: {} posts en {}".format(total, filename))
    
    def save_final_results(self, results):
        """Guardar resultados finales"""
        total = sum(len(posts) for posts in results.values())
        
        data = {
            "metadata": {
                "source": "descifrandolaguerra.es",
                "extraction_date": datetime.now().isoformat(),
                "total_posts": total,
                "status": "complete",
                "regions_covered": list(results.keys())
            },
            "results": results
        }
        
        filename = "noticias_final_{}.json".format(datetime.now().strftime("%Y%m%d_%H%M%S"))
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info("\n" + "="*50)
        logger.info("🎉 EXTRACCIÓN COMPLETADA")
        logger.info("📁 Archivo: {}".format(filename))
        logger.info("📊 Total posts: {}".format(total))
        
        for region, posts in results.items():
            logger.info("  {}: {} posts".format(region, len(posts)))

async def main():
    """Función principal optimizada"""
    scraper = OptimizedScraper(headless=True)
    
    logger.info("🚀 INICIANDO EXTRACCIÓN OPTIMIZADA")
    logger.info("Estrategia: Balance velocidad/evasión")
    logger.info("Regiones: {}".format(len(REGIONS)))
    
    start_time = time.time()
    
    try:
        results = await scraper.run_extraction()
        scraper.save_final_results(results)
        
        elapsed = time.time() - start_time
        logger.info("⏱️  Tiempo total: {:.1f}s".format(elapsed))
        
    except Exception as e:
        logger.error("❌ Error crítico: {}".format(e))
        # Guardar resultados parciales si hay
        if scraper.partial_results:
            scraper.save_final_results(scraper.partial_results)
        raise

if __name__ == "__main__":
    asyncio.run(main())