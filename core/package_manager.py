import subprocess
import sys
# Import helper pintar dari file sebelah
from core.package_utils import PackageUtils

class PackageManager:
    def __init__(self):
        # Inisialisasi helper utils-nya
        self.utils = PackageUtils()

    # ==================== CHECKER ENGINES ====================

    def check_apt_exists(self, package: str) -> bool:
        try:
            result = subprocess.run(["apt-cache", "show", package], capture_output=True, text=True)
            return result.returncode == 0
        except Exception: return False

    def check_snap_exists(self, package: str) -> bool:
        try:
            result = subprocess.run(["snap", "info", package], capture_output=True, text=True)
            return result.returncode == 0
        except Exception: return False

    def check_flatpak_exists(self, package: str) -> bool:
        try:
            result = subprocess.run(["flatpak", "search", package], capture_output=True, text=True)
            return len(result.stdout.strip()) > 0
        except Exception: return False

    # ==================== CORE ACTIONS ====================

    def smart_list(self):
        """Menampilkan SEMUA aplikasi terinstal dari APT, Snap, dan Flatpak tanpa pengecualian"""
        print("📊 [one] Mengumpulkan seluruh daftar aplikasi terinstal di sistem kamu...")
        print("\n================ APPS TERINSTAL DI SISTEM ================")

        # 1. Flatpak Terinstal
        try:
            flat_res = subprocess.run(["flatpak", "list", "--app"], capture_output=True, text=True)
            flat_lines = flat_res.stdout.strip().split("\n")
            print("\n🚀 Flatpak / Flathub Apps:")
            if flat_lines and flat_lines[0] != "":
                for line in flat_lines:
                    parts = line.split("\t")
                    if len(parts) >= 2:
                        print(f"  ├─ 📌 {parts[0].strip()} ")
                        print(f"  │  └─ ID: {parts[1].strip()}")
            else: print("  └─ (Tidak ada aplikasi Flatpak terinstal)")
        except Exception: print("  └─ (Gagal membaca data Flatpak)")

        # 2. Snap Terinstal
        try:
            snap_res = subprocess.run(["snap", "list"], capture_output=True, text=True)
            snap_lines = snap_res.stdout.strip().split("\n")
            print("\n🛍️ Snap Store Apps:")
            if len(snap_lines) > 1:
                for line in snap_lines[1:]:
                    parts = [p for p in line.split(" ") if p]
                    if parts:
                        if parts[0] in ["core", "core20", "core22", "snapd", "bare", "gtk-common-themes"]: continue
                        print(f"  ├─ 📌 {parts[0]}\n  │  └─ Versi: {parts[1]}")
            else: print("  └─ (Tidak ada aplikasi Snap terinstal)")
        except Exception: print("  └─ (Gagal membaca data Snap)")
        
        # 3. APT Terinstal Bawaan User (TAMPIL SEMUA!)
        try:
            apt_res = subprocess.run(["apt-mark", "showmanual"], capture_output=True, text=True)
            apt_lines = apt_res.stdout.strip().split("\n")
            print("\n📦 APT (Native Ubuntu) User Apps:")
            if apt_lines and apt_lines[0] != "":
                # Filter biar library system bawaan OS (yang diawali 'lib') ga ikut rontok mengotori terminal
                user_apps = [pkg for pkg in apt_lines if not pkg.startswith("lib") and not pkg.startswith("fonts-")]
                
                # Kita looping SEMUANYA tanpa batas [:15] lagi!
                for pkg in user_apps:
                    print(f"  ├─ 📌 {pkg}")
                
                print(f"\n  ✨ Total: {len(user_apps)} paket APT manual berhasil ditampilkan.")
            else: 
                print("  └─ (Tidak ada paket manual terinstal)")
        except Exception: 
            print("  └─ (Gagal membaca data APT)")

        print("\n==========================================================")


    def smart_search(self, query: str):
        # Memanggil filter typo dari file utils
        query = self.utils.fix_typo_or_alias(query)
        
        print(f"🔍 [one] Mencari paket '{query}'...")
        found_any = False
        print(f"\n================ HASIL SMART SEARCH: {query} ================")

        try:
            apt_res = subprocess.run(["apt-cache", "search", query], capture_output=True, text=True)
            apt_lines = [line for line in apt_res.stdout.strip().split("\n") if " - " in line]
            if apt_lines:
                print("\n📦 APT (Native Ubuntu):")
                for line in apt_lines[:3]:
                    name, desc = line.split(" - ", 1)
                    print(f"  ├─ 📌 {name.strip()}\n  │  └─ 📝 {desc.strip()[:60]}...")
                found_any = True
        except Exception: pass

        try:
            snap_res = subprocess.run(["snap", "find", query], capture_output=True, text=True)
            snap_lines = snap_res.stdout.strip().split("\n")
            if len(snap_lines) > 1:
                print("\n🛍️ Snap Store:")
                for line in snap_lines[1:4]:
                    parts = [p for p in line.split(" ") if p]
                    if parts: print(f"  ├─ 📌 {parts[0]}\n  │  └─ 📝 Paket via Snap")
                found_any = True
        except Exception: pass

        try:
            flat_res = subprocess.run(["flatpak", "search", query], capture_output=True, text=True)
            flat_lines = flat_res.stdout.strip().split("\n")
            if flat_lines and flat_lines[0] != "":
                print("\n🚀 Flatpak / Flathub:")
                for line in flat_lines[:3]:
                    parts = line.split("\t")
                    if len(parts) >= 2: print(f"  ├─ 📌 {parts[1].strip()} ({parts[0].strip()})")
                found_any = True
        except Exception: pass

        if not found_any: print(f"\n❌ Paket '{query}' tidak ditemukan.")
        print("\n=======================================================")

    def smart_install(self, package: str):
        package = self.utils.fix_typo_or_alias(package)
        print(f"🔍 [one] Mencari jalur instalasi terbaik untuk '{package}'...")

        if self.check_apt_exists(package):
            print(f"📦 [one] Paket ditemukan di APT! Memulai instalasi...")
            try:
                subprocess.run(["sudo", "apt-get", "install", "-y", package], check=True)
                print(f"🎉 [one] Sukses menginstal '{package}' via APT.")
                return
            except Exception: pass

        if self.check_snap_exists(package):
            print(f"🛍️ [one] Paket ditemukan di Snap! Memulai instalasi...")
            try:
                subprocess.run(["sudo", "snap", "install", package], check=True)
                print(f"🎉 [one] Sukses menginstal '{package}' via Snap.")
                return
            except Exception: pass

        if self.check_flatpak_exists(package):
            print(f"🚀 [one] Paket ditemukan di Flatpak! Memulai instalasi...")
            try:
                subprocess.run(["flatpak", "install", "flathub", package, "-y"], check=True)
                print(f"🎉 [one] Sukses menginstal '{package}' via Flatpak.")
                return
            except Exception: pass

        print(f"\n❌ [one] Maaf sayang, '{package}' tidak dapat dieksekusi.")

    def smart_remove(self, package: str):
        package = self.utils.fix_typo_or_alias(package)
        print(f"🗑️ [one] Mencari di mana '{package}' terinstal untuk dihapus...")

        try:
            check_snap = subprocess.run(["snap", "list", package], capture_output=True, text=True)
            if check_snap.returncode == 0:
                print(f"🛍️ [one] Mendeteksi di Snap. Menghapus...")
                subprocess.run(["sudo", "snap", "remove", package], check=True)
                return
        except Exception: pass

        try:
            check_flat = subprocess.run(["flatpak", "info", package], capture_output=True, text=True)
            if check_flat.returncode == 0:
                print(f"🚀 [one] Mendeteksi di Flatpak. Menghapus...")
                subprocess.run(["flatpak", "uninstall", package, "-y"], check=True)
                return
        except Exception: pass

        print(f"📦 [one] Mencoba menghapus via APT...")
        try:
            subprocess.run(["sudo", "apt-get", "remove", "-y", package], check=True)
        except Exception: print(f"❌ [one] Gagal menghapus paket '{package}'.")

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    manager = PackageManager()
    
    if action == "list": manager.smart_list()
    elif action == "search" and len(sys.argv) > 2: manager.smart_search(sys.argv[2])
    elif action == "install" and len(sys.argv) > 2: manager.smart_install(sys.argv[2])
    elif action == "remove" and len(sys.argv) > 2: manager.smart_remove(sys.argv[2])
    else: print("❌ Format salah. Gunakan: list | search [paket] | install [paket] | remove [paket]")