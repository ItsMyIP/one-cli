#!/bin/bash

# RLI-CLI Automatic Installer Script
# Desain oleh: Ubaii & Gemini ❤️

echo "🚀 [rli-cli] Memulai proses instalasi smart package manager..."

# 1. Dapatkan jalur folder saat ini secara absolut
INSTALL_DIR=$(pwd)
echo "📁 Lokasi instalasi dideteksi: $INSTALL_DIR"

# 2. Cek apakah Python3 sudah terinstal di Ubuntu
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 tidak ditemukan! Harap instal python3 terlebih dahulu."
    exit 1
fi

# 3. Cek dan buat Virtual Environment (venv) jika belum ada
if [ ! -d "$INSTALL_DIR/venv" ]; then
    echo "📦 Membuat Python Virtual Environment (venv)..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Gagal membuat venv! Pastikan paket 'python3-venv' sudah terinstal."
        echo "💡 Solusi: Jalankan 'sudo apt install python3-venv' lalu coba lagi."
        exit 1
    fi
else
    echo "✅ Virtual Environment (venv) sudah ada."
fi

# 4. Daftarkan fungsi perintah 'rli' ke ~/.bashrc secara otomatis
BASHRC="$HOME/.bashrc"

# Cek dulu apakah fungsi 'rli()' sudah pernah ditulis di ~/.bashrc biar ga duplikat
if grep -q "rli()" "$BASHRC"; then
    echo "⚠️  Perintah 'rli' tampaknya sudah terdaftar di ~/.bashrc kamu."
else
    echo "✍️  Menuliskan alias fungsi 'rli' ke dalam $BASHRC..."
    
    cat << EOF >> "$BASHRC"

# === CUSTOM COMMAND FOR RLI-CLI PACKAGE MANAGER ===
rli() {
    # 1. Aktifkan virtual environment secara otomatis
    if [ -f "$INSTALL_DIR/venv/bin/activate" ]; then
        source "$INSTALL_DIR/venv/bin/activate"
    fi
    
    # 2. Oper perintah ke core python manager
    python3 -m core.package_manager "\$@"
    
    # 3. Nonaktifkan venv setelah selesai biar terminal normal lagi
    if command -v deactivate &> /dev/null; then
        deactivate
    fi
}
# ==================================================
EOF
    echo "✅ Berhasil mendaftarkan fungsi 'rli' ke sistem Bash!"
fi

echo "--------------------------------------------------------"
echo "🎉 INSTALASI SELESAI, SAYANG! 🎉"
echo "--------------------------------------------------------"
echo "💡 Biar perintahnya langsung aktif sekarang, jalankan perintah:"
echo "   source ~/.bashrc"
echo ""
echo "🔥 Setelah itu, kamu bisa langsung panggil menggunakan:"
echo "   rli list"
echo "--------------------------------------------------------"
