import pygame
import random
import sys
import math

# setting layar game
LEBAR_LAYAR = 700
TINGGI_LAYAR = 550
UKURAN_KOTAK = 25
KOLOM = LEBAR_LAYAR // UKURAN_KOTAK
BARIS = (TINGGI_LAYAR - 100) // UKURAN_KOTAK
FPS = 5


# warna warni
WARNA_LATAR = (15, 17, 26)
WARNA_GRID = (25, 28, 42)
WARNA_PANEL = (20, 23, 36)
WARNA_KEPALA = (80, 220, 120)
WARNA_BADAN = (50, 170, 90)
WARNA_BADAN2 = (40, 140, 75)
WARNA_MATA = (255, 255, 255)
WARNA_PUPIL = (10, 10, 10)
WARNA_MAKANAN = (255, 90, 90)
WARNA_MKN_GLOW = (255, 140, 140)
WARNA_BONUS = (255, 210, 50)
WARNA_BNS_GLOW = (255, 240, 120)
WARNA_RINTANGAN = (90, 100, 130)
WARNA_RNTG2 = (70, 80, 110)
WARNA_TEKS = (220, 225, 240)
WARNA_SKOR = (80, 220, 120)
WARNA_JUDUL = (80, 220, 120)
PUTIH = (255, 255, 255)
WARNA_MATI = (220, 60, 60)
WARNA_BINGKAI = (40, 45, 65)


# class game object
class GameObject:

    def __init__(self, x, y, warna):
        self.x = x
        self.y = y
        self.color = warna
        self.active = True

    def ambil_rect(self):
        return pygame.Rect(
            self.x * UKURAN_KOTAK,
            self.y * UKURAN_KOTAK + 100,
            UKURAN_KOTAK,
            UKURAN_KOTAK,
        )

    def gambar(self, layar):
        raise NotImplementedError("Class turunan harus membuat method gambar() sendiri")

    def __repr__(self):
        return f"{self.__class__.__name__}(x={self.x}, y={self.y})"


# class uler
class Snake(GameObject):

    ARAH_GERAK = {
        "ATAS": (0, -1),
        "BAWAH": (0, 1),
        "KIRI": (-1, 0),
        "KANAN": (1, 0),
    }

    def __init__(self, mulai_x, mulai_y):
        super().__init__(mulai_x, mulai_y, WARNA_KEPALA)
        self.body = [
            (mulai_x, mulai_y),
            (mulai_x - 1, mulai_y),
            (mulai_x - 2, mulai_y),
        ]
        self.arah = "KANAN"
        self.arah_berikut = "KANAN"
        self.skor = 0
        self.hidup = True
        self.tambah_panjang = 0

    @property
    def kepala(self):
        return self.body[0]

    def ubah_arah(self, arah_baru):
        berlawanan = {
            "ATAS": "BAWAH",
            "BAWAH": "ATAS",
            "KIRI": "KANAN",
            "KANAN": "KIRI",
        }
        if arah_baru != berlawanan.get(self.arah):
            self.arah_berikut = arah_baru

    def gerak(self):
        self.arah = self.arah_berikut
        dx, dy = self.ARAH_GERAK[self.arah]
        hx, hy = self.kepala
        kepala_baru = (hx + dx, hy + dy)

        self.body.insert(0, kepala_baru)
        self.x, self.y = kepala_baru

        if self.tambah_panjang > 0:
            self.tambah_panjang -= 1
        else:
            self.body.pop()

    def cek_tabrak_diri(self):
        return self.kepala in self.body[1:]

    def cek_tabrak_dinding(self):
        hx, hy = self.kepala
        return not (0 <= hx < KOLOM and 0 <= hy < BARIS)

    def tambah_badan(self, jumlah=1):
        self.tambah_panjang += jumlah

    def gambar(self, layar):
        for i, (bx, by) in enumerate(self.body):
            kotak = pygame.Rect(
                bx * UKURAN_KOTAK + 2,
                by * UKURAN_KOTAK + 100 + 2,
                UKURAN_KOTAK - 4,
                UKURAN_KOTAK - 4,
            )
            if i == 0:
                pygame.draw.rect(layar, WARNA_KEPALA, kotak, border_radius=7)
                self._gambar_mata(layar, bx, by)
            else:
                warna = WARNA_BADAN if i % 2 == 0 else WARNA_BADAN2
                pygame.draw.rect(layar, warna, kotak, border_radius=5)

    def _gambar_mata(self, layar, bx, by):
        cx = bx * UKURAN_KOTAK + UKURAN_KOTAK // 2
        cy = by * UKURAN_KOTAK + 100 + UKURAN_KOTAK // 2
        posisi_mata = {
            "KANAN": [(4, -4), (4, 4)],
            "KIRI": [(-4, -4), (-4, 4)],
            "ATAS": [(-4, -4), (4, -4)],
            "BAWAH": [(-4, 4), (4, 4)],
        }
        for ox, oy in posisi_mata.get(self.arah, [(3, -3), (3, 3)]):
            pygame.draw.circle(layar, WARNA_MATA, (cx + ox, cy + oy), 3)
            pygame.draw.circle(layar, WARNA_PUPIL, (cx + ox, cy + oy), 1)


# class food
class Food(GameObject):

    NILAI_POIN = 10

    def __init__(self, x, y, warna=None):
        if warna is None:
            warna = WARNA_MAKANAN
        super().__init__(x, y, warna)
        self.denyut = 0.0

    def perbarui(self):
        self.denyut = (self.denyut + 0.15) % (2 * math.pi)

    def gambar(self, layar):
        radius = int(UKURAN_KOTAK // 2 - 3 + 2 * abs(math.sin(self.denyut)))
        cx = self.x * UKURAN_KOTAK + UKURAN_KOTAK // 2
        cy = self.y * UKURAN_KOTAK + 100 + UKURAN_KOTAK // 2

        permukaan_cahaya = pygame.Surface(
            (UKURAN_KOTAK * 2, UKURAN_KOTAK * 2), pygame.SRCALPHA
        )
        pygame.draw.circle(
            permukaan_cahaya,
            (*WARNA_MKN_GLOW, 60),
            (UKURAN_KOTAK, UKURAN_KOTAK),
            radius + 5,
        )
        layar.blit(permukaan_cahaya, (cx - UKURAN_KOTAK, cy - UKURAN_KOTAK))

        pygame.draw.circle(layar, self.color, (cx, cy), radius)
        # Kilap putih kecil di pojok atas
        pygame.draw.circle(layar, PUTIH, (cx - 2, cy - 2), max(2, radius // 3))

    def __repr__(self):
        return f"Food(x={self.x}, y={self.y}, poin={self.NILAI_POIN})"


# class bonus food
class BonusFood(Food):

    NILAI_POIN = 30
    TAMBAH_BADAN = 2

    def __init__(self, x, y):
        super().__init__(x, y, WARNA_BONUS)
        self.sisa_waktu = 80

    def perbarui(self):
        super().perbarui()
        self.sisa_waktu -= 1
        if self.sisa_waktu <= 0:
            self.active = False

    def gambar(self, layar):
        if self.sisa_waktu < 20 and self.sisa_waktu % 4 < 2:
            return

        cx = self.x * UKURAN_KOTAK + UKURAN_KOTAK // 2
        cy = self.y * UKURAN_KOTAK + 100 + UKURAN_KOTAK // 2
        r_luar = UKURAN_KOTAK // 2 - 2 + int(2 * abs(math.sin(self.denyut)))
        r_dalam = r_luar // 2

        permukaan_cahaya = pygame.Surface(
            (UKURAN_KOTAK * 2, UKURAN_KOTAK * 2), pygame.SRCALPHA
        )
        pygame.draw.circle(
            permukaan_cahaya,
            (*WARNA_BNS_GLOW, 80),
            (UKURAN_KOTAK, UKURAN_KOTAK),
            r_luar + 4,
        )
        layar.blit(permukaan_cahaya, (cx - UKURAN_KOTAK, cy - UKURAN_KOTAK))

        titik_bintang = self._hitung_titik_bintang(cx, cy, r_luar, r_dalam, 5)
        pygame.draw.polygon(layar, self.color, titik_bintang)
        pygame.draw.polygon(layar, PUTIH, titik_bintang, 1)

    @staticmethod
    def _hitung_titik_bintang(cx, cy, r_luar, r_dalam, n):
        titik = []
        for i in range(2 * n):
            r = r_luar if i % 2 == 0 else r_dalam
            sudut = math.pi / n * i - math.pi / 2
            titik.append((cx + r * math.cos(sudut), cy + r * math.sin(sudut)))
        return titik

    def __repr__(self):
        return f"BonusFood(x={self.x}, y={self.y}, poin={self.NILAI_POIN}, sisa={self.sisa_waktu})"


# class rintangan
class Obstacle(GameObject):

    def __init__(self, x, y):
        super().__init__(x, y, WARNA_RINTANGAN)

    def gambar(self, layar):
        kotak = pygame.Rect(
            self.x * UKURAN_KOTAK + 1,
            self.y * UKURAN_KOTAK + 100 + 1,
            UKURAN_KOTAK - 2,
            UKURAN_KOTAK - 2,
        )
        pygame.draw.rect(layar, self.color, kotak, border_radius=3)
        dalam = kotak.inflate(-6, -6)
        pygame.draw.rect(layar, WARNA_RNTG2, dalam, border_radius=2)
        pygame.draw.rect(layar, WARNA_BINGKAI, kotak, 1, border_radius=3)

    def __repr__(self):
        return f"Obstacle(x={self.x}, y={self.y})"


# class game
class Game:
    def __init__(self):
        pygame.init()
        self.layar = pygame.display.set_mode((LEBAR_LAYAR, TINGGI_LAYAR))
        pygame.display.set_caption("Snake Game - Tugas UTS PBO")
        self.jam = pygame.time.Clock()

        # Persiapan font teks
        self.font_judul = pygame.font.SysFont("Consolas", 28, bold=True)
        self.font_kecil = pygame.font.SysFont("Consolas", 14)
        self.font_skor = pygame.font.SysFont("Consolas", 22, bold=True)
        self.font_besar = pygame.font.SysFont("Consolas", 36, bold=True)
        self.font_sedang = pygame.font.SysFont("Consolas", 16)

        self.skor_terbaik = 0
        self._mulai_ulang()

    def _mulai_ulang(self):
        self.ular = Snake(KOLOM // 2, BARIS // 2)
        self.makanan = self._spawn_makanan()
        self.bonus = None
        self.rintangan = self._buat_rintangan()
        self.frame = 0
        self.status = "MAIN"
        self.hitung_bonus = 0

    def _spawn_makanan(self, kelas=Food):
        posisi_terpakai = set(self.ular.body) if hasattr(self, "ular") else set()
        if hasattr(self, "rintangan"):
            posisi_terpakai |= {(r.x, r.y) for r in self.rintangan}
        while True:
            x = random.randint(0, KOLOM - 1)
            y = random.randint(0, BARIS - 1)
            if (x, y) not in posisi_terpakai:
                return kelas(x, y)

    def _buat_rintangan(self):
        daftar = []
        terpakai = set(self.ular.body)
        percobaan = 0
        while len(daftar) < 6 and percobaan < 200:
            percobaan += 1
            x = random.randint(2, KOLOM - 3)
            y = random.randint(2, BARIS - 3)
            if (x, y) not in terpakai:
                daftar.append(Obstacle(x, y))
                terpakai.add((x, y))
        return daftar

    def _tabrak_rintangan(self, posisi):
        return any(r.x == posisi[0] and r.y == posisi[1] for r in self.rintangan)

    # game loop utama
    def jalankan(self):
        while True:
            self._tangani_input()
            if self.status == "MAIN":
                self._perbarui()
            self._render()
            self.jam.tick(FPS)

    def _tangani_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.status == "MAIN":
                    peta_tombol = {
                        pygame.K_UP: "ATAS",
                        pygame.K_w: "ATAS",
                        pygame.K_DOWN: "BAWAH",
                        pygame.K_s: "BAWAH",
                        pygame.K_LEFT: "KIRI",
                        pygame.K_a: "KIRI",
                        pygame.K_RIGHT: "KANAN",
                        pygame.K_d: "KANAN",
                    }
                    if event.key in peta_tombol:
                        self.ular.ubah_arah(peta_tombol[event.key])

                if event.key == pygame.K_r:
                    self._mulai_ulang()

                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

    def _perbarui(self):
        self.frame += 1
        self.ular.gerak()

        if self.ular.cek_tabrak_dinding():
            self._akhiri_permainan()
            return

        if self.ular.cek_tabrak_diri():
            self._akhiri_permainan()
            return

        if self._tabrak_rintangan(self.ular.kepala):
            self._akhiri_permainan()
            return

        if self.ular.kepala == (self.makanan.x, self.makanan.y):
            self.ular.skor += Food.NILAI_POIN
            self.ular.tambah_badan(1)
            self.makanan = self._spawn_makanan()

        if self.bonus and self.bonus.active:
            if self.ular.kepala == (self.bonus.x, self.bonus.y):
                self.ular.skor += BonusFood.NILAI_POIN
                self.ular.tambah_badan(BonusFood.TAMBAH_BADAN)
                self.bonus = None
                self.hitung_bonus = 0

        self.makanan.perbarui()
        if self.bonus:
            self.bonus.perbarui()
            if not self.bonus.active:
                self.bonus = None

        self.hitung_bonus += 1
        if self.hitung_bonus >= 100 and self.bonus is None:
            self.bonus = self._spawn_makanan(BonusFood)
            self.hitung_bonus = 0

        if self.ular.skor > self.skor_terbaik:
            self.skor_terbaik = self.ular.skor

    def _akhiri_permainan(self):
        self.ular.hidup = False
        self.status = "MATI"

    # render tampilan
    def _render(self):
        self.layar.fill(WARNA_LATAR)
        self._gambar_grid()
        self._gambar_panel_skor()

        if self.status in ("MAIN", "MATI"):
            for r in self.rintangan:
                r.gambar(self.layar)
            self.makanan.gambar(self.layar)
            if self.bonus and self.bonus.active:
                self.bonus.gambar(self.layar)
            self.ular.gambar(self.layar)

        if self.status == "MATI":
            self._gambar_layar_mati()

        pygame.display.flip()

    def _gambar_grid(self):
        atas = 100
        for x in range(0, LEBAR_LAYAR, UKURAN_KOTAK):
            pygame.draw.line(self.layar, WARNA_GRID, (x, atas), (x, TINGGI_LAYAR), 1)
        for y in range(atas, TINGGI_LAYAR, UKURAN_KOTAK):
            pygame.draw.line(self.layar, WARNA_GRID, (0, y), (LEBAR_LAYAR, y), 1)
        pygame.draw.rect(
            self.layar, WARNA_BINGKAI, (0, atas, LEBAR_LAYAR, TINGGI_LAYAR - atas), 2
        )

    def _gambar_panel_skor(self):
        pygame.draw.rect(self.layar, WARNA_PANEL, (0, 0, LEBAR_LAYAR, 98))
        pygame.draw.line(self.layar, WARNA_BINGKAI, (0, 98), (LEBAR_LAYAR, 98), 2)

        judul = self.font_judul.render("SNAKE GAME", True, WARNA_JUDUL)
        self.layar.blit(judul, (18, 12))

        sub = self.font_kecil.render(
            "Tugas UTS - Pemrograman Berbasis Objek", True, (100, 110, 140)
        )
        self.layar.blit(sub, (20, 46))

        self._tampilkan_angka(460, 10, "SKOR", str(self.ular.skor), WARNA_SKOR)
        self._tampilkan_angka(580, 10, "TERBAIK", str(self.skor_terbaik), WARNA_BONUS)

        info = self.font_kecil.render(
            f"Panjang: {len(self.ular.body)}    [WASD/Panah] Gerak    [R] Ulangi    [ESC] Keluar",
            True,
            (90, 100, 130),
        )
        self.layar.blit(info, (18, 70))

    def _tampilkan_angka(self, x, y, label, nilai, warna_nilai):
        teks_label = self.font_kecil.render(label, True, (100, 110, 140))
        teks_nilai = self.font_skor.render(nilai, True, warna_nilai)
        self.layar.blit(teks_label, (x, y))
        self.layar.blit(teks_nilai, (x, y + 18))

    def _gambar_layar_mati(self):
        lapisan = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR - 100), pygame.SRCALPHA)
        lapisan.fill((10, 12, 20, 180))
        self.layar.blit(lapisan, (0, 100))

        cx = LEBAR_LAYAR // 2
        cy = TINGGI_LAYAR // 2

        t1 = self.font_besar.render("PERMAINAN SELESAI", True, WARNA_MATI)
        t2 = self.font_skor.render(f"Skor Kamu   : {self.ular.skor}", True, WARNA_TEKS)
        t3 = self.font_skor.render(
            f"Skor Terbaik: {self.skor_terbaik}", True, WARNA_BONUS
        )
        t4 = self.font_sedang.render("Tekan [R] untuk main lagi", True, (140, 150, 180))

        self.layar.blit(t1, t1.get_rect(center=(cx, cy - 55)))
        self.layar.blit(t2, t2.get_rect(center=(cx, cy + 5)))
        self.layar.blit(t3, t3.get_rect(center=(cx, cy + 35)))
        self.layar.blit(t4, t4.get_rect(center=(cx, cy + 80)))


# program utama
if __name__ == "__main__":
    game = Game()
    game.jalankan()
