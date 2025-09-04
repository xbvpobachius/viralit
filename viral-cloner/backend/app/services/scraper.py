import os
import time
import subprocess
import random
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, StaleElementReferenceException
from app.models import Video

REELS_PER_MODE = {
    "parcial": 10,
    "media": 50,
    "total": 100
}
HORAS_VIDEO_DIA = {
    1: ["17:00"],
    2: ["12:00", "18:00"],
    3: ["11:00", "15:00", "20:00"]
}

def iniciar_driver(headless=False):
    options = Options()
    if headless:
        options.add_argument("--headless")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--log-level=3")  # Suppress Chrome logs
    options.add_argument("--disable-blink-features=AutomationControlled")  # Avoid detection
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Add random user agent
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]
    options.add_argument(f"user-agent={random.choice(user_agents)}")
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    
    # Execute script to avoid detection
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def aceptar_cookies(driver):
    try:
        time.sleep(2)
        # Try multiple cookie button selectors
        selectors = [
            "//button[.//*[contains(text(),'Aceptar') or contains(text(),'Accept')]]",
            "//button[contains(text(),'Aceptar')]",
            "//button[contains(text(),'Accept')]",
            "//button[contains(@class, '_a9--')]"
        ]
        
        for selector in selectors:
            try:
                btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, selector)))
                btn.click()
                time.sleep(1)
                break
            except:
                continue
    except Exception:
        pass

def obtener_reels_y_likes(driver, cuenta, max_reels, ya_descargados):
    driver.get(f"https://www.instagram.com/{cuenta}/reels/")
    aceptar_cookies(driver)
    time.sleep(3)  # Initial wait for page to load
    
    reels_info = []
    seen_shortcodes = set(ya_descargados)
    consecutive_empty_scrolls = 0
    max_consecutive_empty_scrolls = 5
    max_scroll_attempts = 50
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    print(f"Starting to scrape reels from {cuenta}")
    
    while len(reels_info) < max_reels and consecutive_empty_scrolls < max_consecutive_empty_scrolls:
        # Find all reel elements
        try:
            reels = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.XPATH, "//a[contains(@href, '/reel/')]"))
            )
        except TimeoutException:
            print("Timeout waiting for reels to load")
            consecutive_empty_scrolls += 1
            continue
            
        print(f"Found {len(reels)} reel elements on page")
        
        # Process each reel
        new_reels_this_iteration = 0
        for reel in reels:
            try:
                url = reel.get_attribute('href')
                if not url or "/reel/" not in url:
                    continue
                    
                shortcode = url.split("/reel/")[1].strip("/")
                if shortcode in seen_shortcodes:
                    continue
                    
                # Try to get likes without opening the reel
                likes = 0
                description = ""
                
                # Try to find likes in the grid view
                try:
                    # Scroll to the reel to make it visible
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", reel)
                    time.sleep(0.5)
                    
                    # Try multiple selectors for likes
                    like_selectors = [
                        ".//span[contains(@class, '_aacl') and contains(text(), '.')]",
                        ".//span[contains(@class, '_aacl') and contains(text(), ',')]",
                        ".//span[contains(@class, '_aacl') and contains(text(), ' ')]",
                        ".//div[contains(@class, '_aauu')]/span"
                    ]
                    
                    for selector in like_selectors:
                        try:
                            like_elem = reel.find_element(By.XPATH, selector)
                            likes_text = like_elem.text
                            if likes_text and any(c.isdigit() for c in likes_text):
                                likes = int(likes_text.replace('.', '').replace(',', '').replace(' ', ''))
                                break
                        except:
                            continue
                except Exception as e:
                    print(f"Error extracting likes from grid: {e}")
                
                # If we couldn't get likes from grid, open the reel page
                if likes == 0:
                    try:
                        # Open in new tab
                        driver.execute_script("window.open(arguments[0]);", url)
                        driver.switch_to.window(driver.window_handles[1])
                        time.sleep(random.uniform(1, 3))
                        
                        # Extract likes
                        try:
                            WebDriverWait(driver, 10).until(
                                EC.presence_of_element_located((By.XPATH, "//section//span[contains(@class,'_aamw')]"))
                            )
                            like_elem = driver.find_element(By.XPATH, "//section//span[contains(@class,'_aamw')]")
                            likes_text = like_elem.text
                            likes = int(likes_text.replace('.', '').replace(',', '').replace(' ', '')) if likes_text else 0
                        except (NoSuchElementException, TimeoutException, ValueError):
                            likes = 0
                            
                        # Extract description
                        try:
                            WebDriverWait(driver, 10).until(
                                EC.presence_of_element_located((By.XPATH, "//div[@data-testid='media-caption-text']"))
                            )
                            desc_elem = driver.find_element(By.XPATH, "//div[@data-testid='media-caption-text']")
                            description = desc_elem.text
                        except (NoSuchElementException, TimeoutException):
                            try:
                                desc_elem = driver.find_element(By.XPATH, "//span[contains(@class, '_aacl')]")
                                description = desc_elem.text
                            except NoSuchElementException:
                                description = ""
                        
                        # Go back to reels page
                        driver.close()
                        driver.switch_to.window(driver.window_handles[0])
                        time.sleep(0.5)
                    except Exception as e:
                        print(f"Error processing reel page: {e}")
                        # Try to go back to reels page
                        try:
                            if len(driver.window_handles) > 1:
                                driver.close()
                                driver.switch_to.window(driver.window_handles[0])
                        except:
                            pass
                
                # Add to our list
                reels_info.append({
                    'url': url,
                    'shortcode': shortcode,
                    'likes': likes,
                    'description': description,
                    'account': cuenta
                })
                seen_shortcodes.add(shortcode)
                new_reels_this_iteration += 1
                
                # Print progress
                print(f"Scraped {len(reels_info)}/{max_reels} reels from {cuenta} (Likes: {likes})")
                
                # Check if we have enough reels
                if len(reels_info) >= max_reels:
                    break
                    
            except StaleElementReferenceException:
                # Element is no longer attached to DOM, continue to next
                continue
            except Exception as e:
                print(f"Error processing reel: {e}")
                continue
        
        # If no new reels were found in this iteration, increment counter
        if new_reels_this_iteration == 0:
            consecutive_empty_scrolls += 1
            print(f"No new reels found. Consecutive empty scrolls: {consecutive_empty_scrolls}")
        else:
            consecutive_empty_scrolls = 0
            
        # Scroll down to load more content
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        
        # Wait for content to load
        time.sleep(random.uniform(2, 4))
        
        # Check if new content loaded by comparing scroll height
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            consecutive_empty_scrolls += 1
        else:
            consecutive_empty_scrolls = 0
            last_height = new_height
    
    print(f"Finished scraping from {cuenta}. Total reels collected: {len(reels_info)}")
    return reels_info

def obtener_reels_desde_multiples_cuentas(driver, cuentas, total_reels, ya_descargados):
    all_reels = []
    reels_per_account = total_reels // len(cuentas)
    
    for cuenta in cuentas:
        print(f"Scraping from account: {cuenta}")
        reels = obtener_reels_y_likes(driver, cuenta, reels_per_account, ya_descargados)
        all_reels.extend(reels)
        # Update seen shortcodes with the ones we just processed
        for reel in reels:
            ya_descargados.add(reel['shortcode'])
    
    # If we didn't get enough reels, try to get more from the first account
    if len(all_reels) < total_reels and cuentas:
        remaining = total_reels - len(all_reels)
        print(f"Need {remaining} more reels, getting from {cuentas[0]}")
        additional_reels = obtener_reels_y_likes(driver, cuentas[0], remaining, ya_descargados)
        all_reels.extend(additional_reels)
    
    # Sort all reels by likes (descending)
    all_reels.sort(key=lambda x: x['likes'], reverse=True)
    
    # Randomly select from top reels to get a mix but still favoring high likes
    top_percentage = 0.7
    top_count = max(int(len(all_reels) * top_percentage), total_reels)
    top_reels = all_reels[:top_count]
    
    # If we have more than needed, randomly select the required number
    if len(top_reels) > total_reels:
        selected_reels = random.sample(top_reels, total_reels)
    else:
        selected_reels = top_reels
    
    return selected_reels

def guardar_likes_txt(reels, carpeta):
    txt = os.path.join(carpeta, "reels_likes.txt")
    with open(txt, "w", encoding="utf-8") as f:
        for idx, reel in enumerate(reels, 1):
            f.write(f"{idx}. {reel['url']} - {reel['likes']} likes - {reel['shortcode']} - {reel['description']} - Account: {reel.get('account', 'N/A')}\n")

def leer_shortcodes_descargados(carpeta):
    txt = os.path.join(carpeta, "reels_likes.txt")
    if not os.path.exists(txt):
        return set()
    with open(txt, "r", encoding="utf-8") as f:
        lines = f.readlines()
    codes = set()
    for line in lines:
        if "/reel/" in line:
            code = line.split("/reel/")[1].split("/")[0]
            codes.add(code)
    return codes

def download_reels_with_ytdlp(reels, carpeta):
    if not os.path.exists(carpeta):
        os.makedirs(carpeta)
    descargados = []
    for idx, reel in enumerate(reels, 1):
        filename = os.path.join(carpeta, f"reel_{idx}_{reel['shortcode']}_{reel['likes']}_likes.mp4")
        if os.path.exists(filename):
            descargados.append(reel['shortcode'])
            continue
        print(f"[{idx}] Descargando {reel['url']} ({reel['likes']} likes) from {reel.get('account', 'N/A')}")
        cmd = [
            "yt-dlp",
            "--add-header", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "-f", "mp4",
            "-o", filename,
            reel['url']
        ]
        try:
            subprocess.run(cmd, check=True, timeout=60)
            descargados.append(reel['shortcode'])
        except subprocess.TimeoutExpired:
            print(f"Timeout al descargar {reel['url']}")
        except Exception as e:
            print(f"Error al descargar {reel['url']}: {e}")
    return descargados

def programar_en_calendario(user, reels, db):
    videos_por_dia = user.videos_por_dia
    horas = HORAS_VIDEO_DIA.get(videos_por_dia, ["17:00"])
    fecha_inicio = datetime.now().date()
    for i, reel in enumerate(reels):
        dia = fecha_inicio + timedelta(days=(i // videos_por_dia))
        hora = horas[i % videos_por_dia]
        filename = f"reel_{i+1}_{reel['shortcode']}_{reel['likes']}_likes.mp4"
        video = Video(
            user_id=user.id,
            filename=os.path.join(user.ig_username, filename),
            scheduled_time=datetime.strptime(f"{dia} {hora}", "%Y-%m-%d %H:%M"),
            published=False,
            description=reel.get("description", "")
        )
        db.add(video)
    db.commit()

def scrape_reels_and_schedule(user, db):
    modo = user.tipo_clonacion
    total_reels = REELS_PER_MODE.get(modo, 10)
    carpeta_usuario = os.path.join("media", user.ig_username)
    shortcodes_descargados = leer_shortcodes_descargados(carpeta_usuario)
    
    # Get multiple accounts from user settings
    target_accounts = getattr(user, 'target_accounts', [user.target_account])
    
    print(f"Starting to scrape {total_reels} reels from {len(target_accounts)} accounts")
    
    driver = iniciar_driver(headless=False)
    reels = obtener_reels_desde_multiples_cuentas(driver, target_accounts, total_reels, shortcodes_descargados)
    driver.quit()
    
    if len(reels) < total_reels:
        print(f"Warning: Only found {len(reels)} reels out of {total_reels} requested")
    
    download_reels_with_ytdlp(reels, carpeta_usuario)
    guardar_likes_txt(reels, carpeta_usuario)
    print(f"{len(reels)} reels descargados y likes guardados en {carpeta_usuario}")
    programar_en_calendario(user, reels, db)

    if modo == "total":
        while True:
            usados = leer_shortcodes_descargados(carpeta_usuario)
            files = [f for f in os.listdir(carpeta_usuario) if f.endswith(".mp4")]
            quedan = len([f for f in files if f.split("_")[2] not in usados])
            if quedan <= 1:
                print("Descargando lote extra de 100 nuevos reels (modo total)...")
                driver = iniciar_driver(headless=False)
                reels = obtener_reels_desde_multiples_cuentas(driver, target_accounts, 100, usados)
                driver.quit()
                nuevos = download_reels_with_ytdlp(reels, carpeta_usuario)
                guardar_likes_txt(reels, carpeta_usuario)
                if not nuevos:
                    print("No hay más reels nuevos disponibles para descargar.")
                    break
            time.sleep(60*10)  # Espera 10 minutos antes de volver a comprobar