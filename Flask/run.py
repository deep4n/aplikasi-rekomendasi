# run.py
from app import app

# Menjalankan aplikasi Flask
if __name__ == '__main__':
    app.run(debug=True)
    
from app import routes  # Mengimpor routes setelah aplikasi Flask diinisialisasi
