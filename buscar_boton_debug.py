#!/usr/bin/env python3
"""
🔍 REVE AI DEBUG SCRIPT - PLAYWRIGHT AUTOMATION
=============================================

Script para debuggear el proceso de login y generación en Reve AI.
Muestra cada paso del proceso y permite inspección manual.

Author: AI Assistant for Novatide Labs
"""

import asyncio
from playwright.async_api import async_playwright


async def debug_reve_ai():
    """Debug script para explorar Reve AI paso a paso."""
    print("🔍 INICIANDO DEBUG DE REVE AI")
    print("="*50)
    
    # Credenciales
    email = "a.anand@novatidelabs.com"
    password = "novatidelabs123"
    
    async with async_playwright() as p:
        # Lanzar browser en modo NO headless para ver el proceso
        print("🌐 Abriendo browser (modo visual)...")
        browser = await p.chromium.launch(
            headless=False,  # VISIBLE para debug
            slow_mo=2000,    # Slow motion para ver cada acción
            args=['--start-maximized']
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            accept_downloads=True
        )
        
        page = await context.new_page()
        
        try:
            # Paso 1: Ir a Reve AI
            print("\n📍 PASO 1: Navegando a https://preview.reve.art/app")
            await page.goto("https://preview.reve.art/app")
            
            # Pausa para ver la página
            print("⏸️ Esperando 5 segundos para que cargue...")
            await page.wait_for_timeout(5000)
            
            # Paso 2: Esperar a que se carguen los web components
            print("\n🔍 PASO 2: Esperando carga de web components...")
            
            # Tomar screenshot inicial
            await page.screenshot(path="debug_step1_initial_page.png")
            print("📸 Screenshot inicial guardado: debug_step1_initial_page.png")
            
            # Esperar a que se cargue rv-header-unauthed
            print("⏳ Esperando a que se cargue rv-header-unauthed...")
            try:
                await page.wait_for_selector("rv-header-unauthed", timeout=15000)
                print("✅ rv-header-unauthed encontrado")
                
                # Esperar un poco más para que el JavaScript termine de cargar
                await page.wait_for_timeout(3000)
                
            except Exception as e:
                print(f"⚠️ Error esperando rv-header-unauthed: {e}")
            
            # Buscar prompt area (si ya estamos logueados)
            prompt_area = await page.query_selector("rv-prompt-area#prompt-area")
            if prompt_area:
                print("✅ Prompt area encontrada - ya estamos logueados!")
            else:
                print("❌ Prompt area no encontrada - necesitamos login")
                
                # Paso 3: Buscar campos de email y password
                print("\n📧 PASO 3: Buscando campos de email y password...")
                
                # Buscar campos de email
                email_selectors = [
                    "input[type='email']",
                    "input[name='email']", 
                    "input[placeholder*='email' i]",
                    "input[placeholder*='Email' i]",
                    "#email",
                    "[data-testid='email']",
                    "rv-header-unauthed input[type='email']",
                    "rv-header-unauthed input[name='email']"
                ]
                
                email_found = False
                for selector in email_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        if elements:
                            print(f"✅ Campo email encontrado: {selector} ({len(elements)} elementos)")
                            email_found = True
                            
                            # Intentar llenar el primer campo encontrado
                            try:
                                await elements[0].fill(email)
                                print(f"📧 Email ingresado exitosamente: {email}")
                                break
                            except Exception as e:
                                print(f"⚠️ Error llenando email: {e}")
                    except Exception as e:
                        print(f"❌ Error con selector {selector}: {e}")
                
                if not email_found:
                    print("❌ No se encontró campo de email")
                
                # Buscar campos de password
                password_selectors = [
                    "input[type='password']",
                    "input[name='password']",
                    "#password",
                    "[data-testid='password']",
                    "rv-header-unauthed input[type='password']",
                    "rv-header-unauthed input[name='password']"
                ]
                
                password_found = False
                for selector in password_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        if elements:
                            print(f"✅ Campo password encontrado: {selector} ({len(elements)} elementos)")
                            password_found = True
                            
                            # Intentar llenar el primer campo encontrado
                            try:
                                await elements[0].fill(password)
                                print(f"🔒 Password ingresado exitosamente")
                                break
                            except Exception as e:
                                print(f"⚠️ Error llenando password: {e}")
                    except Exception as e:
                        print(f"❌ Error con selector {selector}: {e}")
                
                if not password_found:
                    print("❌ No se encontró campo de password")
                
                # Paso 4: Buscar botón "Login with email"
                print("\n🔐 PASO 4: Buscando botón 'Login with email'...")
                
                # Primero intentar con selectores específicos de texto
                login_button_selectors = [
                    "button:has-text('Login with email')",
                    "a:has-text('Login with email')",
                    "button:has-text('Login')",
                    "button:has-text('Sign In')",
                    "a:has-text('Sign In')",
                    "[data-testid='login']",
                    "[data-testid='signin']"
                ]
                
                login_button_found = False
                for selector in login_button_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        if elements:
                            print(f"✅ {selector}: {len(elements)} elementos encontrados")
                            for i, elem in enumerate(elements):
                                text = await elem.text_content()
                                text = text.strip() if text else ""
                                print(f"      {i+1}. Texto: '{text}'" if text else f"      {i+1}. Sin texto")
                                
                                # Si encontramos el botón correcto, hacer click
                                if text and ("login with email" in text.lower() or "login" in text.lower() or "sign in" in text.lower()):
                                    try:
                                        print(f"🚀 Haciendo click en: '{text}'")
                                        await elem.click()
                                        login_button_found = True
                                        
                                        # Esperar a que se procese el login
                                        print("⏳ Esperando respuesta del login...")
                                        await page.wait_for_timeout(5000)
                                        break
                                    except Exception as e:
                                        print(f"⚠️ Error haciendo click en botón: {e}")
                            
                            if login_button_found:
                                break
                    except Exception as e:
                        print(f"❌ Error con selector {selector}: {e}")
                
                # Si no encontramos botón con texto, probar botones sin texto (submit, etc.)
                if not login_button_found:
                    print("\n🔄 Intentando botones sin texto específico...")
                    
                    fallback_selectors = [
                        "button[type='submit']",
                        "rv-header-unauthed button[type='submit']",
                        "rv-header-unauthed button"
                    ]
                    
                    for selector in fallback_selectors:
                        try:
                            elements = await page.query_selector_all(selector)
                            if elements:
                                print(f"✅ Probando {selector}: {len(elements)} elementos")
                                for i, elem in enumerate(elements):
                                    try:
                                        # Verificar si el botón es visible
                                        if await elem.is_visible():
                                            print(f"🚀 Haciendo click en botón {i+1} ({selector})")
                                            await elem.click()
                                            login_button_found = True
                                            
                                            # Esperar a que se procese el login
                                            print("⏳ Esperando respuesta del login...")
                                            await page.wait_for_timeout(5000)
                                            break
                                    except Exception as e:
                                        print(f"⚠️ Error haciendo click en botón {i+1}: {e}")
                                
                                if login_button_found:
                                    break
                        except Exception as e:
                            print(f"❌ Error con selector {selector}: {e}")
                
                # Si aún no funciona, probar Enter en el campo de password
                if not login_button_found:
                    print("\n⌨️ Intentando presionar Enter en el campo de password...")
                    try:
                        password_field = await page.query_selector("input[type='password']")
                        if password_field:
                            await password_field.press("Enter")
                            print("✅ Enter presionado en campo de password")
                            login_button_found = True
                            
                            # Esperar a que se procese el login
                            print("⏳ Esperando respuesta del login...")
                            await page.wait_for_timeout(5000)
                    except Exception as e:
                        print(f"⚠️ Error presionando Enter: {e}")
                
                if not login_button_found:
                    print("❌ No se pudo completar el login")
                
                # Verificar si el login fue exitoso
                print("\n✅ PASO 5: Verificando si el login fue exitoso...")
                try:
                    # Buscar prompt area después del login
                    prompt_area_after = await page.wait_for_selector("rv-prompt-area#prompt-area", timeout=10000)
                    if prompt_area_after:
                        print("🎉 ¡LOGIN EXITOSO! Prompt area encontrada")
                    else:
                        print("❌ Login falló - prompt area no encontrada")
                except Exception as e:
                    print(f"❌ Login falló: {e}")
                
                # Tomar screenshot después del login
                await page.screenshot(path="debug_step5_after_login.png")
                print("📸 Screenshot después del login: debug_step5_after_login.png")
            
            # Paso 6: Análisis del HTML actual
            print("\n📄 PASO 6: Guardando HTML actual para análisis...")
            html_content = await page.content()
            
            # Guardar HTML completo
            with open("debug_page_html_after_login.html", "w", encoding="utf-8") as f:
                f.write(html_content)
            print("💾 HTML actualizado guardado: debug_page_html_after_login.html")
            
            # Paso 7: Ajustar zoom y buscar campo de prompt
            print("\n🚀 PASO 7: Ajustando zoom y buscando campo de prompt...")
            
            # Ajustar zoom para ver mejor los elementos
            try:
                print("🔍 Ajustando zoom de la página...")
                await page.evaluate("document.body.style.zoom = '0.8'")
                await page.wait_for_timeout(2000)
                print("✅ Zoom ajustado a 80%")
            except Exception as e:
                print(f"⚠️ Error ajustando zoom: {e}")
            
            # Hacer scroll hacia el prompt area
            try:
                print("📜 Haciendo scroll hacia prompt area...")
                await page.evaluate("document.querySelector('rv-prompt-area#prompt-area').scrollIntoView()")
                await page.wait_for_timeout(1000)
                print("✅ Scroll completado")
            except Exception as e:
                print(f"⚠️ Error haciendo scroll: {e}")
            
            # Lista ampliada de selectores para el campo de prompt
            prompt_selectors = [
                # Elementos dentro de rv-prompt-area
                "rv-prompt-area#prompt-area textarea",
                "rv-prompt-area#prompt-area input[type='text']",
                "rv-prompt-area#prompt-area [contenteditable='true']",
                "rv-prompt-area#prompt-area [contenteditable]",
                "rv-prompt-area div[contenteditable='true']",
                "rv-prompt-area div[contenteditable]",
                
                # Selectores por placeholder
                "[placeholder*='prompt' i]",
                "[placeholder*='describe' i]",
                "[placeholder*='What do you want to create' i]",
                "[placeholder*='Enter your prompt' i]",
                
                # Selectores generales
                "textarea",
                "input[type='text']",
                "[data-testid='prompt']",
                "[role='textbox']"
            ]
            
            prompt_found = False
            prompt_element = None
            
            for selector in prompt_selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    for element in elements:
                        if await element.is_visible():
                            print(f"✅ Campo de prompt visible encontrado: {selector}")
                            
                            # Intentar escribir un prompt de prueba
                            test_prompt = "flat design Bitcoin illustration"
                            
                            try:
                                # Intentar con fill primero
                                await element.fill(test_prompt)
                                print(f"📝 Prompt ingresado con fill(): {test_prompt}")
                                prompt_found = True
                                prompt_element = element
                                break
                            except:
                                try:
                                    # Si es contenteditable, usar type
                                    await element.click()
                                    await element.type(test_prompt)
                                    print(f"📝 Prompt ingresado con type(): {test_prompt}")
                                    prompt_found = True
                                    prompt_element = element
                                    break
                                except:
                                    try:
                                        # Usar evaluate para elementos custom
                                        await page.evaluate(f"arguments[0].textContent = '{test_prompt}'", element)
                                        print(f"📝 Prompt ingresado con evaluate(): {test_prompt}")
                                        prompt_found = True
                                        prompt_element = element
                                        break
                                    except Exception as e:
                                        print(f"⚠️ Error ingresando prompt: {e}")
                    
                    if prompt_found:
                        break
                        
                except Exception as e:
                    print(f"❌ Error con selector {selector}: {e}")
            
            if not prompt_found:
                print("❌ No se encontró campo de prompt funcional")
                
                # Intentar encontrar cualquier elemento dentro de rv-prompt-area
                print("🔍 Analizando elementos dentro de rv-prompt-area...")
                try:
                    prompt_area = await page.query_selector("rv-prompt-area#prompt-area")
                    if prompt_area:
                        # Tomar screenshot del prompt area específicamente
                        await prompt_area.screenshot(path="debug_prompt_area.png")
                        print("📸 Screenshot del prompt area: debug_prompt_area.png")
                        
                        # Listar todos los elementos clickeables dentro
                        clickable_elements = await prompt_area.query_selector_all("div, span, input, textarea, [contenteditable]")
                        print(f"🔍 Encontrados {len(clickable_elements)} elementos dentro de prompt-area")
                        
                        # Intentar hacer click en el primer elemento que parezca editable
                        for i, elem in enumerate(clickable_elements[:3]):
                            try:
                                await elem.click()
                                await page.wait_for_timeout(500)
                                await page.keyboard.type(test_prompt)
                                print(f"📝 Prompt ingresado via click + keyboard en elemento {i+1}")
                                prompt_found = True
                                break
                            except Exception as e:
                                print(f"⚠️ Error con elemento {i+1}: {e}")
                                
                except Exception as e:
                    print(f"❌ Error analizando prompt-area: {e}")
            
            # Paso 8: Buscar y hacer click en botón de generar
            print("\n🎨 PASO 8: Buscando y ejecutando botón de generar...")
            
            generate_selectors = [
                # Botones con texto específico
                "button:has-text('Generate')",
                "button:has-text('Create')",
                "button:has-text('Create Image')",
                "button:has-text('Generate Image')",
                "[data-testid='generate']",
                "[data-testid='create']",
                
                # Botones dentro de prompt area
                "rv-prompt-area#prompt-area button",
                "rv-prompt-area button",
                ".prompt button",
                
                # Botones submit
                "button[type='submit']"
            ]
            
            generate_button_found = False
            
            for selector in generate_selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        print(f"✅ {selector}: {len(elements)} elementos encontrados")
                        
                        for i, elem in enumerate(elements):
                            try:
                                if await elem.is_visible():
                                    text = await elem.text_content()
                                    text = text.strip() if text else ""
                                    
                                    if text:
                                        print(f"      {i+1}. Texto visible: '{text}'")
                                        # Si tiene texto de generar, hacer click
                                        if any(word in text.lower() for word in ['generate', 'create', 'submit']):
                                            print(f"🚀 Haciendo click en botón: '{text}'")
                                            await elem.click()
                                            generate_button_found = True
                                            break
                                    else:
                                        print(f"      {i+1}. Botón visible sin texto")
                                        # Si está dentro de prompt-area y no tiene texto, probablemente es el botón
                                        if "prompt-area" in selector:
                                            print(f"🚀 Haciendo click en botón sin texto en prompt-area")
                                            await elem.click()
                                            generate_button_found = True
                                            break
                            except Exception as e:
                                print(f"      {i+1}. Error: {e}")
                        
                        if generate_button_found:
                            break
                            
                except Exception as e:
                    print(f"❌ Error con selector {selector}: {e}")
            
            # Si encontramos y clickeamos un botón, esperar a que se generen las imágenes
            if generate_button_found:
                print("⏳ Esperando generación de imágenes...")
                await page.wait_for_timeout(10000)  # Esperar 10 segundos
                
                # Tomar screenshot después de la generación
                await page.screenshot(path="debug_after_generation.png")
                print("📸 Screenshot después de generación: debug_after_generation.png")
                
                # Esperar más tiempo para generación completa con manejo de errores
                print("\n🖼️ PASO 9: Esperando tiempo adicional para generación...")
                try:
                    # Verificar que la página sigue activa
                    await page.evaluate("document.title")
                    print("✅ Página activa - esperando generación...")
                    
                    # Esperar en intervalos más pequeños para detectar cambios
                    for i in range(6):  # 6 x 5 segundos = 30 segundos total
                        try:
                            await page.wait_for_timeout(5000)
                            await page.evaluate("document.title")  # Verificar que sigue activa
                            print(f"⏳ Esperando... {(i+1)*5}s / 30s")
                        except Exception as e:
                            print(f"⚠️ Página cerrada o redirigida en {(i+1)*5}s: {e}")
                            break
                    
                    print("✅ Espera adicional completada")
                except Exception as e:
                    print(f"⚠️ Error durante espera adicional: {e}")
                    print("🔄 Continuando con búsqueda de imágenes...")
                
                # Buscar TODO tipo de elementos de imagen con manejo de errores
                print("\n🔍 PASO 10: Búsqueda EXHAUSTIVA de imágenes generadas...")
                
                try:
                    # Verificar que la página sigue disponible
                    await page.evaluate("document.title")
                    print("✅ Página disponible para búsqueda")
                except Exception as e:
                    print(f"❌ Página no disponible: {e}")
                    print("🔄 Intentando continuar con búsqueda limitada...")
                
                # Expandir búsqueda a TODO el documento
                image_selectors = [
                    # Imágenes con src específicos
                    "img",
                    "img[src]",
                    "img[src*='generated']",
                    "img[src*='result']",
                    "img[src*='reve']",
                    "img[src*='ai']",
                    "img[src*='.png']",
                    "img[src*='.jpg']",
                    "img[src*='.webp']",
                    
                    # Canvas elements
                    "canvas",
                    
                    # Enlaces de descarga
                    "a[download]",
                    "a[href*='download']",
                    "a[href*='.png']",
                    "a[href*='.jpg']",
                    
                    # Botones de descarga
                    "button:has-text('Download')",
                    "button:has-text('Save')",
                    "[data-testid='download']",
                    "[data-testid='save']",
                    ".download-button",
                    ".save-button",
                    
                    # Elementos de resultado/galería
                    ".result-image",
                    ".generated-image",
                    ".result",
                    ".output",
                    ".gallery",
                    ".image-grid",
                    "[data-testid='result']",
                    "[data-testid='output']",
                    
                    # Elementos específicos de RevAI
                    "rv-gallery",
                    "rv-result",
                    "rv-image",
                    "rv-output",
                    "rv-prompt-area img",
                    "rv-prompt-area canvas",
                    
                    # Cualquier elemento con imagen de fondo
                    "[style*='background-image']"
                ]
                
                total_images_found = 0
                all_found_elements = []
                page_available = True
                
                for selector in image_selectors:
                    if not page_available:
                        print(f"⚠️ Saltando selector {selector} - página no disponible")
                        continue
                    try:
                        elements = await page.query_selector_all(selector)
                        if elements:
                            visible_elements = []
                            for elem in elements:
                                try:
                                    if await elem.is_visible():
                                        visible_elements.append(elem)
                                except:
                                    pass
                            
                            if visible_elements:
                                print(f"✅ {selector}: {len(visible_elements)} elementos VISIBLES encontrados")
                                total_images_found += len(visible_elements)
                                all_found_elements.extend(visible_elements)
                                
                                # Mostrar detalles de algunos elementos
                                for i, elem in enumerate(visible_elements[:3]):
                                    try:
                                        tag_name = await elem.evaluate("el => el.tagName")
                                        src = await elem.get_attribute("src") if tag_name.lower() == "img" else None
                                        href = await elem.get_attribute("href") if tag_name.lower() == "a" else None
                                        
                                        if src:
                                            print(f"      📸 {i+1}. IMG src: {src[:100]}...")
                                        elif href:
                                            print(f"      🔗 {i+1}. LINK href: {href[:100]}...")
                                        else:
                                            print(f"      🔲 {i+1}. {tag_name} element")
                                    except:
                                        print(f"      ❓ {i+1}. Element details unavailable")
                    except Exception as e:
                        if "Target page, context or browser has been closed" in str(e) or "Target closed" in str(e):
                            print(f"❌ Página cerrada durante selector {selector}")
                            page_available = False
                        else:
                            print(f"❌ Error con selector {selector}: {e}")
                
                # Análisis del HTML completo
                print(f"\n📊 RESUMEN DE BÚSQUEDA:")
                print(f"🔍 Total elementos de imagen encontrados: {total_images_found}")
                
                # Tomar screenshot final mejorado
                try:
                    await page.screenshot(path="debug_final_exhaustive_search.png")
                    print("📸 Screenshot final exhaustivo: debug_final_exhaustive_search.png")
                except Exception as e:
                    print(f"⚠️ No se pudo tomar screenshot final: {e}")
                
                # Guardar HTML actualizado
                try:
                    final_html = await page.content()
                    with open("debug_final_page_state.html", "w", encoding="utf-8") as f:
                        f.write(final_html)
                    print("💾 HTML final guardado: debug_final_page_state.html")
                except Exception as e:
                    print(f"⚠️ No se pudo guardar HTML final: {e}")
                
                if total_images_found > 0:
                    print(f"🎉 ¡BÚSQUEDA EXITOSA! Encontrados {total_images_found} elementos de imagen")
                    
                    # Intentar descargar algunos elementos (si la página sigue disponible)
                    if page_available:
                        print("\n💾 PASO 11: Intentando interactuar con elementos encontrados...")
                        for i, elem in enumerate(all_found_elements[:5]):
                            try:
                                tag_name = await elem.evaluate("el => el.tagName")
                                print(f"🔄 Intentando click en elemento {i+1} ({tag_name})")
                                await elem.click()
                                await page.wait_for_timeout(2000)
                            except Exception as e:
                                if "Target page, context or browser has been closed" in str(e):
                                    print(f"❌ Página cerrada durante click en elemento {i+1}")
                                    break
                                else:
                                    print(f"⚠️ Error con elemento {i+1}: {e}")
                    else:
                        print("\n⚠️ PASO 11: Página no disponible para interacción con elementos")
                else:
                    print("⚠️ No se encontraron elementos de imagen visibles")
                    
            else:
                print("❌ No se pudo encontrar o hacer click en botón de generar")
                
                # Como último recurso, intentar Enter en el campo de prompt
                if prompt_found and prompt_element:
                    try:
                        print("⌨️ Intentando Enter en campo de prompt como último recurso...")
                        await prompt_element.press("Enter")
                        print("✅ Enter presionado en campo de prompt")
                        
                        # Esperar generación
                        await page.wait_for_timeout(10000)
                        await page.screenshot(path="debug_after_enter_generation.png")
                        print("📸 Screenshot después de Enter: debug_after_enter_generation.png")
                        
                    except Exception as e:
                        print(f"⚠️ Error con Enter: {e}")
            
            # Tomar screenshot final
            await page.screenshot(path="debug_step8_final.png")
            print("📸 Screenshot final guardado: debug_step8_final.png")
            
            # Pausa final para inspección manual
            print("\n⏸️ PAUSA PARA INSPECCIÓN MANUAL")
            print("La ventana del browser permanecerá abierta por 30 segundos")
            print("Puedes inspeccionar manualmente los elementos")
            await page.wait_for_timeout(30000)
            
        except Exception as e:
            print(f"❌ Error durante debug: {e}")
            await page.screenshot(path="debug_error.png")
            print("📸 Screenshot de error guardado: debug_error.png")
        
        finally:
            await browser.close()
            print("\n✅ Debug completado")


if __name__ == "__main__":
    print("🔍 Iniciando script de debug de Reve AI...")
    asyncio.run(debug_reve_ai())
