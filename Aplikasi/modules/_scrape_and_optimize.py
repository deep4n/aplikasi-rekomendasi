from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import os
from urllib.parse import urlparse, parse_qs
import time
import re
from modules import *  # Mengimpor fungsi read_seo_recommendations dari db_crud.py

# Tentukan folder output tetap
output_folder = r'C:\Users\mhddf\OneDrive\Dokumen\Kuliah\SMT 8\TA\SEO\Aplikasi\Aplikasi Rekomendasi\Flask\app\article'

# Fungsi untuk menambahkan base URL pada file HTML
def add_base_url_to_links(soup, base_url="https://tujuhsembilan.com"):
    for tag in soup.find_all(['img', 'link']):
        if 'srcset' in tag.attrs:
            srcset = tag.attrs['srcset']
            # Pisahkan URL yang ada dalam srcset, misalnya: url1 1x, url2 2x
            srcset_urls = [url.strip().split(' ')[0] for url in srcset.split(',')]
            # Modifikasi setiap URL dalam srcset
            new_srcset = []
            for url in srcset_urls:
                if not url.startswith("https://"):
                    url = base_url + url if url.startswith('/') else url
                new_srcset.append(url)
            # Gabungkan kembali URL yang sudah dimodifikasi
            tag.attrs['srcset'] = ', '.join([f'{url} {srcset.split(" ")[1]}' if len(url.split()) > 1 else url for url in new_srcset])

        # Tangani imagesrcset (jika ada) dengan cara yang sama
        if 'imagesrcset' in tag.attrs:
            imagesrcset = tag.attrs['imagesrcset']
            # Pisahkan URL yang ada dalam imagesrcset, misalnya: url1 1x, url2 2x
            imagesrcset_urls = [url.strip().split(' ')[0] for url in imagesrcset.split(',')]
            # Modifikasi setiap URL dalam imagesrcset
            new_imagesrcset = []
            for url in imagesrcset_urls:
                if not url.startswith("https://"):
                    url = base_url + url if url.startswith('/') else url
                new_imagesrcset.append(url)
            # Gabungkan kembali URL yang sudah dimodifikasi
            tag.attrs['imagesrcset'] = ', '.join([f'{url} {imagesrcset.split(" ")[1]}' if len(url.split()) > 1 else url for url in new_imagesrcset])

    for tag in soup.find_all(['link', 'script', 'img']):
        if 'href' in tag.attrs:
            original_link = tag.attrs['href']
            if not any(keyword in original_link for keyword in ['webpack', 'media']):
                if not original_link.startswith("https://"):
                    tag.attrs['href'] = base_url + original_link if original_link.startswith('/') else original_link
        if 'src' in tag.attrs:
            original_src = tag.attrs['src']
            if not any(keyword in original_src for keyword in ['webpack', 'media']):
                if not original_src.startswith("https://"):
                    tag.attrs['src'] = base_url + original_src if original_src.startswith('/') else original_src

# Fungsi untuk membuat driver selenium
def create_driver():
    options = Options()
    options.headless = False  # Menjalankan browser dengan UI (untuk debug)
    driver = webdriver.Chrome(options=options)
    return driver

# Fungsi utama scraping halaman web
def optimize(url):
    driver = create_driver()
    wait = WebDriverWait(driver, 20)  # Menunggu hingga elemen dimuat
    data = []

    try:
        # Buka halaman artikel dari URL input pengguna
        driver.get(url)

        # Tunggu hingga elemen yang menunjukkan halaman dimuat (misalnya judul artikel <h1>)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))  # Tunggu hingga elemen h1 muncul
        time.sleep(5)  # Memberikan waktu ekstra untuk elemen lainnya dimuat

        # Verifikasi URL yang dimuat
        current_url = driver.current_url
        print(f"URL yang dimuat: {current_url}")
        
        # Jika halaman utama dimuat, alihkan ke halaman artikel sesuai dengan input URL
        if current_url == "https://tujuhsembilan.com/":
            print("Halaman utama dimuat, mengalihkan ke halaman artikel...")
            driver.get(url)  # Arahkan ke halaman artikel yang diinginkan
            time.sleep(5)  # Tunggu sebentar untuk memastikan pengalihan selesai
            current_url = driver.current_url  # Verifikasi URL setelah pengalihan

        # Verifikasi apakah URL yang dimuat sudah benar
        if current_url != url:
            print(f"URL yang dimuat masih berbeda dari yang diinginkan. Pengalihan tidak berhasil.")
            return None
        
        # Jika halaman artikel yang benar telah dimuat, lanjutkan dengan scraping
        print(f"\nScraping halaman: {current_url}")

        html_content = driver.page_source
        soup = BeautifulSoup(html_content, 'html.parser')
        
        add_base_url_to_links(soup)
        
        # Ambil meta description
        meta_description_tag = soup.find("meta", attrs={"name": "description"})
        meta_description = meta_description_tag["content"] if meta_description_tag else "Tidak ada deskripsi"
        
        # Ambil judul artikel dari <h1>
        title_tag = soup.find("h1")
        title = title_tag.get_text(strip=True) if title_tag else "Tidak ada judul"
        
        # Print hasil meta description dan title untuk memastikan bahwa kita mendapatkannya dengan benar
        print("Meta Description:", meta_description)
        print("Title:", title)

        # Ambil ID artikel dari URL
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)
        article_id = query_params.get("id", [None])[0]
        article_title = query_params.get("title", [None])[0]

        # Ambil rekomendasi SEO dari database berdasarkan artikel ID
        seo_recommendations = get_seo_recommendations(article_id)

        # Cek apakah data ditemukan
        if seo_recommendations:
            # Mengakses nilai berdasarkan nama kolom karena seo_recommendations adalah RealDictRow
            new_title = seo_recommendations['recommended_title']
            new_meta_description = seo_recommendations['recommended_meta_description']
            new_url = seo_recommendations['recommended_url']
        else:
            new_title = "Default Optimized Title"
            new_meta_description = "Default Optimized Meta Description"
            new_url = "/default-optimized-url"
            
        baseline_file_name = f"{article_id}.html"
        optimized_file_name = re.sub(r'[^\w\-]', '', new_url.strip('/')) + ".html"

        # Buat path lengkap
        baseline_file_path = os.path.join(output_folder, baseline_file_name)
        optimized_file_path = os.path.join(output_folder, optimized_file_name)

        # Simpan baseline (tanpa optimasi)
        with open(baseline_file_path, 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))

        # Optimasi isi HTML
        if title_tag:
            title_tag.string = new_title
        if soup.title:
            soup.title.string = new_title

        meta_description_tag = soup.find('meta', {'name': 'description'})
        if meta_description_tag:
            meta_description_tag['content'] = new_meta_description
        else:
            meta_tag = soup.new_tag("meta", attrs={"name": "description", "content": new_meta_description})
            soup.head.append(meta_tag)

        for meta_tag in soup.find_all("meta", attrs={"name": lambda x: x and "title" in x.lower()}):
            meta_tag['content'] = new_title
        for meta_tag in soup.find_all("meta", attrs={"property": lambda x: x and "title" in x.lower()}):
            meta_tag['content'] = new_title

        # Simpan file hasil optimasi
        with open(optimized_file_path, 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))

        print(f"\n✅ Berhasil disimpan:\n- Baseline: {baseline_file_path}\n- Optimized: {optimized_file_path}")

    finally:
        driver.quit()