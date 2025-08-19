# db_crud.py
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def get_conn():
    try:
        connection = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS")
        )
        return connection
    except Exception as e:
        print(f"Error: {e}")
        return None

import re

# Fungsi untuk membuat artikel baru atau memperbarui yang sudah ada
def create_or_update_article(article_id, title, content, meta_description, url):
    conn = get_conn()
    cur = conn.cursor()

    # Cek apakah article_id sudah ada di database
    cur.execute("SELECT COUNT(*) FROM articles WHERE article_id = %s", (article_id,))
    count = cur.fetchone()[0]

    if count > 0:
        # Jika data sudah ada, lakukan UPDATE
        cur.execute("""
            UPDATE articles
            SET title = %s, content = %s, meta_description = %s, url = %s
            WHERE article_id = %s
        """, (title, content, meta_description, url, article_id))
        print(f"Artikel dengan ID '{article_id}' berhasil diperbarui.")
    else:
        # Jika data belum ada, lakukan INSERT
        cur.execute("""
            INSERT INTO articles (article_id, title, content, meta_description, url)
            VALUES (%s, %s, %s, %s, %s)
        """, (article_id, title, content, meta_description, url))
        print(f"Artikel '{title}' berhasil disimpan.")

    # Commit perubahan dan tutup koneksi
    conn.commit()
    cur.close()
    conn.close()


# # Fungsi untuk mengambil konten artikel berdasarkan article_id
# def get_content_by_article_id(article_id):
#     conn = get_conn()
#     cur = conn.cursor()
#     cur.execute("SELECT content FROM articles WHERE article_id = %s", (article_id,))
#     result = cur.fetchone()
#     cur.close()
#     conn.close()
#     if result:
#         return result[0]
#     else:
#         return None

# # Fungsi untuk mendapatkan artikel berdasarkan judul
# def get_article_by_title(title):
#     conn = get_conn()
#     cur = conn.cursor()
#     cur.execute("SELECT article_id, content FROM articles WHERE title = %s", (title,))
#     result = cur.fetchone()
#     cur.close()
#     conn.close()
#     return result  # result[0] = article_id, result[1] = content jika ditemukan, None jika tidak

# # Fungsi untuk mendapatkan semua judul artikel
# def get_all_article_titles():
#     conn = get_conn()
#     cur = conn.cursor()
#     cur.execute("SELECT title FROM articles ORDER BY title")
#     results = cur.fetchall()
#     results = [row[0] for row in results]
#     cur.close()
#     conn.close()
#     return results

# # Fungsi untuk membuat rekomendasi SEO untuk artikel
# def create_seo(article_id, recommended_title, recommended_meta_description, recommended_url, keyword, popularity_score):
#     conn = get_conn()
#     cur = conn.cursor()
#     cur.execute(
#         """INSERT INTO seo (article_id, recommended_title, recommended_meta_description, recommended_url, keyword, popularity_score)
#            VALUES (%s, %s, %s, %s, %s, %s)""",
#         (article_id, recommended_title, recommended_meta_description, recommended_url, keyword, popularity_score)
#     )
#     conn.commit()
#     cur.close()
#     conn.close()

# Fungsi untuk memperbarui rekomendasi SEO
def update_seo(article_id, recommended_title, recommended_meta_description, recommended_url, keyword, popularity_score, long_tail_keyword):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(""" 
        UPDATE seo 
        SET recommended_title = %s,
            recommended_meta_description = %s,
            recommended_url = %s,
            keyword = %s,
            popularity_score = %s,
            long_tail_keyword = %s
        WHERE article_id = %s
    """, (recommended_title, recommended_meta_description, recommended_url, keyword, popularity_score, long_tail_keyword, article_id))
    conn.commit()
    cur.close()
    conn.close()

# Fungsi untuk membaca rekomendasi SEO berdasarkan article_id
def get_seo_by_article_id(article_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT recommended_title, recommended_meta_description, recommended_url, keyword, popularity_score, long_tail_keyword FROM seo WHERE article_id = %s", (article_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# Fungsi untuk mendapatkan article_id berdasarkan judul artikel
def get_article_id_by_title(title):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT article_id FROM articles WHERE title = %s", (title,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row[0] if row else None

import psycopg2.extras

def get_seo_recommendations(article_id):
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)  # Mengubah cursor agar hasil query menjadi dictionary
    query = """
        SELECT recommended_title, recommended_meta_description, recommended_url
        FROM seo
        WHERE article_id = %s
    """
    cur.execute(query, (article_id,))
    results = cur.fetchall()  # Mengambil semua hasil dalam bentuk list of dictionaries
    cur.close()
    conn.close()
    return results[0] if results else None