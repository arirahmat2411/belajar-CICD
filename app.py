import os
import psycopg2
from flask import Flask, render_template
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

def get_db_connection():
    # Pastikan variabel lingkungan sudah benar di file .env
    return psycopg2.connect(
        host=os.getenv('DB_HOST'),
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD')
    )

# Fungsi untuk membuat tabel proyek jika belum ada
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS proyek (
            id SERIAL PRIMARY KEY,
            judul VARCHAR(100),
            tanggal VARCHAR(50),
            deskripsi TEXT,
            img_url TEXT
        );
    ''')
    # Cek jika tabel kosong, masukkan data awal (seed data)
    cur.execute('SELECT COUNT(*) FROM proyek')
    if cur.fetchone()[0] == 0:
        cur.execute('''
            INSERT INTO proyek (judul, tanggal, deskripsi, img_url) VALUES 
            ('Pembersihan Kaca Menara BCA', 'Maret 2026', 'Tim berhasil menyelesaikan pembersihan fasad kaca di ketinggian 230 meter.', 'https://images.unsplash.com/photo-1541888946425-d81bb19480c5?w=500'),
            ('Pengecatan Tower Telekomunikasi', 'Februari 2026', 'Proyek pengecatan ulang struktur tower di area remote.', 'https://images.unsplash.com/photo-1563124803-fb318181673b?w=500')
        ''')
    conn.commit()
    cur.close()
    conn.close()

@app.route('/')
def home():
    # 1. Definisikan data statis
    services = ["Pembersihan Kaca Gedung", "Pengecatan High-Rise", "Inspeksi Struktur", "Instalasi Banner"]

    # 2. Mengambil data Proyek dari Database
    updates = []
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT judul, tanggal, deskripsi, img_url FROM proyek ORDER BY id DESC')
        rows = cur.fetchall()
        cur.close()
        conn.close()

        # Ubah format hasil database agar sesuai dengan format di template
        for row in rows:
            updates.append({
                "proyek": row[0],
                "tanggal": row[1],
                "deskripsi": row[2],
                "img": row[3]
            })
    except Exception as e:
        print(f"Error Database: {e}")

    
    return render_template('index.html', services=services, updates=updates)

# Route untuk test input
@app.route('/test-input')
def test_input():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO proyek (judul, tanggal, deskripsi, img_url) 
            VALUES (%s, %s, %s, %s)
        """, ('Proyek Uji Coba', 'April 2026', 'Data ini diinput dari aplikasi Flask!', 'https://via.placeholder.com/500'))
        
        conn.commit()
        cur.close()
        conn.close()
        return "Berhasil input data dari App ke Database! Silakan cek halaman utama."
    except Exception as e:
        return f"Gagal input: {str(e)}"

if __name__ == '__main__':
    init_db()
    # Debug mode diaktifkan agar lebih mudah melihat error saat development
    app.run(host='0.0.0.0', port=5000, debug=True)