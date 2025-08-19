import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from modules._db import create_or_update_article  # Mengimpor fungsi create_or_update_article dari db_crud.py
from urllib.parse import urlparse, parse_qs  # Untuk mem-parsing URL dan mengambil article_id

# Setup WebDriver
def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # Menjalankan di background (tanpa UI)
    driver = webdriver.Chrome(options=options)
    return driver

# Fungsi untuk mengambil article_id dari URL
def extract_article_id(url):
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)
    article_id = query_params.get('id', [None])[0]  # Ambil article_id dari query string
    return article_id

# Fungsi untuk memverifikasi URL yang dimuat dan mengalihkan jika perlu
def scrape_article(user_url):
    driver = create_driver()
    wait = WebDriverWait(driver, 20)  # Menunggu hingga elemen dimuat
    data = []

    try:
        # Buka halaman artikel dari URL input pengguna
        driver.get(user_url)

        # Tunggu hingga elemen yang menunjukkan halaman dimuat (misalnya judul artikel <h1>)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))  # Tunggu hingga elemen h1 muncul
        time.sleep(5)  # Memberikan waktu ekstra untuk elemen lainnya dimuat

        # Verifikasi URL yang dimuat
        current_url = driver.current_url
        print(f"URL yang dimuat: {current_url}")
        
        # Jika halaman utama dimuat, alihkan ke halaman artikel sesuai dengan input URL
        if current_url == "https://tujuhsembilan.com/":
            print("Halaman utama dimuat, mengalihkan ke halaman artikel...")
            driver.get(user_url)  # Arahkan ke halaman artikel yang diinginkan
            time.sleep(5)  # Tunggu sebentar untuk memastikan pengalihan selesai
            current_url = driver.current_url  # Verifikasi URL setelah pengalihan

        # Verifikasi apakah URL yang dimuat sudah benar
        if current_url != user_url:
            print(f"URL yang dimuat masih berbeda dari yang diinginkan. Pengalihan tidak berhasil.")
            return None
        
        # Jika halaman artikel yang benar telah dimuat, lanjutkan dengan scraping
        print(f"\nScraping halaman: {current_url}")

        # Scraping judul dan konten artikel
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # Ambil meta description
        meta_description_tag = soup.find("meta", attrs={"name": "description"})
        meta_description = meta_description_tag["content"] if meta_description_tag else "Tidak ada deskripsi"
        
        # Ambil judul artikel
        title_tag = soup.find("h1")
        title = title_tag.get_text(strip=True) if title_tag else "Tidak ada judul"

        # Ambil konten artikel (misalnya paragraf <p> dan heading <h2>, <h3>)
        content_list = []
        elements = soup.find_all(["p", "h2", "h3", "h4"])

        for element in elements:
            # Cek apakah elemen berada di dalam <section id="contact"> atau <footer>
            if element.find_parent("section", {"id": "contact"}) or element.find_parent("footer", class_=True):
                continue  # Skip elemen-elemen yang berada dalam section#contact atau footer

            # Tambahkan teks dari setiap elemen yang ditemukan
            content_list.append(element.get_text(strip=True))
        
        content = "\n".join(content_list)

        if not title or not content:
            print("Artikel kosong atau tidak lengkap.")
            return None

        # Menyimpan artikel yang di-scrape (misalnya, dicetak atau disimpan ke file)
        article_id = extract_article_id(user_url)

        if not article_id:
            print("Gagal mendapatkan article_id dari URL.")
            return None

        # Simpan data ke database menggunakan fungsi create_article
        create_or_update_article(article_id, title, content, meta_description, user_url)
        
        data.append({
            'article_id': article_id,
            'judul': title,
            'isi': content,
            'url_pengguna': user_url,
            'deskripsi_meta': meta_description
        })

        print(f"\nTotal artikel disimpan ke database: {len(data)}")

    finally:
        driver.quit()

    return data