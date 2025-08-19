# app/__init__.py
from flask import Flask

# Inisialisasi aplikasi Flask
app = Flask(__name__)

from app import routes  # Mengimpor routes untuk menghubungkan URL dengan fungsi