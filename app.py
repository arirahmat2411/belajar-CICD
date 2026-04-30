import os
import psycopg2
from flask import Flask, render_template
from flask import Flask, render_template, redirect, url_for, request, flash
from dotenv import load_dotenv
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'kopi-hitam-pahit-banget')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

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



@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Validasi manual sederhana
        if username == 'arirahmat' and password == 'kopi_hitam':
            user = User(id='arirahmat')
            login_user(user)
            return redirect(url_for('test_input'))
        else:
            return "Login Gagal! Username atau Password salah."
            
    # Form login sederhana tanpa file HTML terpisah (untuk testing cepat)
    return '''
        <form method="post">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <button type="submit">Login</button>
        </form>
    '''

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

# Route untuk test input
@app.route('/test-input')
@login_required  # <-- Tambahkan baris ini
def test_input():
    # ... isi kode Anda tetap sama ...
    try:
        conn = get_db_connection()
        # ... kode input database ...
        return f"Berhasil input data! Halo {current_user.id}. <a href='/logout'>Logout</a>"
    except Exception as e:
        return f"Gagal input: {str(e)}"

if __name__ == '__main__':
    init_db()
    # Debug mode diaktifkan agar lebih mudah melihat error saat development
    app.run(host='0.0.0.0', port=5252, debug=True)