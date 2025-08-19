from app import app
from flask import request, redirect, url_for, send_from_directory, render_template
import sys
import os
import re
from urllib.parse import urlparse, parse_qs

# Tambahkan path ke folder modules (path ke _db.py)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Aplikasi', 'modules')))
from _db import get_seo_recommendations  # Ganti dengan fungsi/kelas sesuai isi _db.py

# Folder penyimpanan artikel HTML
RESULTS_FOLDER = os.path.join(os.path.dirname(__file__), 'article')

@app.route('/')
def index():
    return render_template('optimasi.html')

@app.route('/article/detail')
def artikel_perusahaan():
    input_url = request.args.get('url')

    if input_url:
        parsed_url = urlparse(input_url)
        query_params = parse_qs(parsed_url.query)
        artikel_id = query_params.get('id', [None])[0]

        if artikel_id:
            seo_recommendations = get_seo_recommendations(artikel_id)

            if seo_recommendations:
                slug = seo_recommendations['recommended_url'].strip('/')
                return redirect(url_for('artikel_optimasi', filename=slug))
            return redirect(url_for('artikel_belum_optimasi', artikel_id=artikel_id))

    return "URL tidak valid atau parameter tidak lengkap.", 404

@app.route('/article/<filename>')
def artikel_optimasi(filename):
    html_filename = f"{filename}.html"
    full_path = os.path.join(RESULTS_FOLDER, html_filename)

    if os.path.exists(full_path):
        return send_from_directory(RESULTS_FOLDER, html_filename)
    return f"File {html_filename} tidak ditemukan.", 404

@app.route('/article_belum_optimasi/<artikel_id>')
def artikel_belum_optimasi(artikel_id):
    return f"Artikel dengan ID {artikel_id} belum dioptimasi.", 404

@app.route('/unauthorized')
def unauthorized():
    return "Akses tidak diberikan.", 403
