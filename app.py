from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'gunung_indonesia_2024_secret_key'

# Data dummy untuk registrasi pendakian
registrasi_data = [
    {
        'id': 'REG001',
        'nama': 'Budi Santoso',
        'nik': '3201234567890123',
        'email': 'budi@email.com',
        'phone': '081234567890',
        'alamat': 'Jl. Merdeka No. 123, Jakarta Pusat',
        'jenisKelamin': 'Laki-laki',
        'tanggalLahir': '1995-05-15',
        'gunung': 'Semeru',
        'jalur': 'Ranu Pani',
        'lokasiJalur': 'Lumajang, Jawa Timur',
        'tanggalMulai': '2024-02-15',
        'tanggalSelesai': '2024-02-18',
        'jumlahAnggota': 4,
        'guide': 'Ya',
        'pengalaman': 'Sudah 5x mendaki',
        'fotoKtp': None,
        'status': 'pending',
        'registeredAt': '2024-01-20 10:30:45'
    },
    {
        'id': 'REG002',
        'nama': 'Siti Aminah',
        'nik': '3301234567890456',
        'email': 'siti@email.com',
        'phone': '082345678901',
        'alamat': 'Jl. Sudirman No. 45, Bandung',
        'jenisKelamin': 'Perempuan',
        'tanggalLahir': '1998-08-20',
        'gunung': 'Rinjani',
        'jalur': 'Senaru',
        'lokasiJalur': 'Lombok Utara, NTB',
        'tanggalMulai': '2024-02-20',
        'tanggalSelesai': '2024-02-23',
        'jumlahAnggota': 2,
        'guide': 'Ya',
        'pengalaman': 'Pemula',
        'fotoKtp': None,
        'status': 'approved',
        'registeredAt': '2024-01-19 14:20:30'
    },
    {
        'id': 'REG003',
        'nama': 'Ahmad Hidayat',
        'nik': '3501234567890789',
        'email': 'ahmad@email.com',
        'phone': '083456789012',
        'alamat': 'Jl. Gatot Subroto No. 78, Surabaya',
        'jenisKelamin': 'Laki-laki',
        'tanggalLahir': '1992-12-10',
        'gunung': 'Bromo',
        'jalur': 'Cemoro Lawang',
        'lokasiJalur': 'Probolinggo, Jawa Timur',
        'tanggalMulai': '2024-02-10',
        'tanggalSelesai': '2024-02-11',
        'jumlahAnggota': 3,
        'guide': 'Tidak',
        'pengalaman': 'Sudah 10x mendaki',
        'fotoKtp': None,
        'status': 'approved',
        'registeredAt': '2024-01-18 09:15:20'
    },
    {
        'id': 'REG004',
        'nama': 'Dewi Lestari',
        'nik': '3201987654321098',
        'email': 'dewi@email.com',
        'phone': '085567890123',
        'alamat': 'Jl. Diponegoro No. 90, Yogyakarta',
        'jenisKelamin': 'Perempuan',
        'tanggalLahir': '1997-03-25',
        'gunung': 'Merbabu',
        'jalur': 'Selo',
        'lokasiJalur': 'Boyolali, Jawa Tengah',
        'tanggalMulai': '2024-02-25',
        'tanggalSelesai': '2024-02-27',
        'jumlahAnggota': 5,
        'guide': 'Ya',
        'pengalaman': 'Sudah 3x mendaki',
        'fotoKtp': None,
        'status': 'pending',
        'registeredAt': '2024-01-21 16:45:10'
    },
    {
        'id': 'REG005',
        'nama': 'Rizki Pratama',
        'nik': '3101234567890321',
        'email': 'rizki@email.com',
        'phone': '087678901234',
        'alamat': 'Jl. Ahmad Yani No. 56, Semarang',
        'jenisKelamin': 'Laki-laki',
        'tanggalLahir': '1994-07-18',
        'gunung': 'Semeru',
        'jalur': 'Ranu Pani',
        'lokasiJalur': 'Lumajang, Jawa Timur',
        'tanggalMulai': '2024-03-01',
        'tanggalSelesai': '2024-03-04',
        'jumlahAnggota': 6,
        'guide': 'Ya',
        'pengalaman': 'Sudah 7x mendaki',
        'fotoKtp': None,
        'status': 'rejected',
        'registeredAt': '2024-01-22 11:20:35'
    }
]

# Data tracking dummy
tracking_data = [
    {
        'id': 'TRK001',
        'registrationId': 'REG002',
        'nama': 'Siti Aminah',
        'gunung': 'Rinjani',
        'lokasi_terakhir': 'Pos 3 - Plawangan Sembalun',
        'altitude': '2639m',
        'status': 'Dalam Perjalanan',
        'waktu_update': '2024-01-20 14:30',
        'koordinat': '-8.4114, 116.4572',
        'suhuUdara': '12°C',
        'kecepatanAngin': '15 km/h'
    },
    {
        'id': 'TRK002',
        'registrationId': 'REG003',
        'nama': 'Ahmad Hidayat',
        'gunung': 'Bromo',
        'lokasi_terakhir': 'Puncak Bromo',
        'altitude': '2329m',
        'status': 'Di Puncak',
        'waktu_update': '2024-01-20 05:45',
        'koordinat': '-7.9425, 112.9531',
        'suhuUdara': '8°C',
        'kecepatanAngin': '20 km/h'
    }
]

# Data gunung dengan jalur
mountains_data = {
    'Semeru': ['Ranu Pani', 'Ranu Kumbolo'],
    'Rinjani': ['Senaru', 'Sembalun', 'Torean'],
    'Bromo': ['Cemoro Lawang', 'Penanjakan'],
    'Merbabu': ['Selo', 'Wenokan', 'Thekelan'],
    'Merapi': ['Selo', 'New Selo', 'Kinahrejo'],
    'Lawu': ['Cemara Kandang', 'Candi Cetho'],
    'Gede': ['Cibodas', 'Gunung Putri'],
    'Pangrango': ['Cibodas', 'Salabintana']
}

# Kredensial admin
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin'

# Decorator untuk proteksi route
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'logged_in' in session:
        return redirect(url_for('login'))
    return redirect(url_for('registrasi'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('registrasi'))
        else:
            return render_template('login.html', error=True)
    
    return render_template('login.html', error=False)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/registrasi')
@login_required
def registrasi():
    return render_template('registrasi.html')

@app.route('/tracking')
@login_required
def tracking():
    return render_template('tracking.html')

# ==================== API ENDPOINTS ====================

@app.route('/api/stats', methods=['GET'])
def api_stats():
    total = len(registrasi_data)
    pending = len([r for r in registrasi_data if r['status'] == 'pending'])
    approved = len([r for r in registrasi_data if r['status'] == 'approved'])
    rejected = len([r for r in registrasi_data if r['status'] == 'rejected'])
    
    return jsonify({
        'success': True,
        'data': {
            'total': total,
            'pending': pending,
            'approved': approved,
            'rejected': rejected
        }
    })

@app.route('/api/registrations', methods=['GET'])
def api_get_registrations():
    return jsonify({
        'success': True,
        'data': registrasi_data
    })

@app.route('/api/mountains', methods=['GET'])
def api_get_mountains():
    return jsonify({
        'success': True,
        'data': mountains_data
    })

@app.route('/api/registrations/<id>/status', methods=['PUT'])
def api_update_status(id):
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['pending', 'approved', 'rejected']:
        return jsonify({
            'success': False,
            'message': 'Status tidak valid'
        }), 400
    
    for reg in registrasi_data:
        if reg['id'] == id:
            reg['status'] = new_status
            return jsonify({
                'success': True,
                'message': f'Status berhasil diupdate menjadi {new_status}',
                'data': reg
            })
    
    return jsonify({
        'success': False,
        'message': 'Registrasi tidak ditemukan'
    }), 404

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    
    existing_ids = [int(r['id'].replace('REG', '')) for r in registrasi_data]
    new_id_num = max(existing_ids) + 1 if existing_ids else 1
    new_id = f'REG{str(new_id_num).zfill(3)}'
    
    new_registrasi = {
        'id': new_id,
        'nama': data.get('nama'),
        'nik': data.get('nik'),
        'email': data.get('email'),
        'phone': data.get('phone'),
        'alamat': data.get('alamat'),
        'jenisKelamin': data.get('jenisKelamin'),
        'tanggalLahir': data.get('tanggalLahir'),
        'gunung': data.get('gunung'),
        'jalur': data.get('jalur'),
        'lokasiJalur': data.get('lokasiJalur'),
        'tanggalMulai': data.get('tanggalMulai'),
        'tanggalSelesai': data.get('tanggalSelesai'),
        'jumlahAnggota': data.get('jumlahAnggota'),
        'guide': data.get('guide'),
        'pengalaman': data.get('pengalaman'),
        'fotoKtp': data.get('fotoKtp'),
        'status': 'pending',
        'registeredAt': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    registrasi_data.append(new_registrasi)
    
    return jsonify({
        'success': True,
        'message': 'Registrasi berhasil',
        'data': new_registrasi
    }), 201

@app.route('/api/tracking', methods=['GET'])
def api_get_tracking():
    return jsonify({
        'success': True,
        'data': tracking_data
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)