import pytest
from datetime import date, timedelta

from hotel import (
    ManajemenKamar,
    ManajemenTamu,
    ManajemenReservasi,
)


# Tanggal dibuat relatif agar pengujian tetap valid kapan pun dijalankan.
CHECK_IN = date.today() + timedelta(days=1)
CHECK_OUT = CHECK_IN + timedelta(days=2)


# FIXTURE: DATA KAMAR DAN RESERVASI
@pytest.fixture
def manajemen_kamar():
    return ManajemenKamar()


@pytest.fixture
def manajemen_reservasi(manajemen_kamar):
    manajemen_tamu = ManajemenTamu()
    manajemen_tamu.tambah_tamu("Budi", "081234567890")

    # Observer dipasang otomatis oleh tambah_reservasi().
    manajemen = ManajemenReservasi(manajemen_kamar, manajemen_tamu)
    manajemen.tambah_reservasi("T001", "101", str(CHECK_IN), str(CHECK_OUT))
    manajemen.tambah_reservasi("T001", "102", str(CHECK_IN), str(CHECK_OUT))
    manajemen.set_tanggal_sistem(str(CHECK_IN))

    return manajemen


def bayar_dan_check_out(manajemen_reservasi):
    manajemen_reservasi.set_tanggal_sistem(str(CHECK_OUT))
    manajemen_reservasi.bayar_reservasi("R001", "Tunai", 1_000_000)
    manajemen_reservasi.check_out("R001")


# TEST CASE 1: CHECK-IN MENGUBAH STATUS KAMAR MENJADI TERISI
def test_check_in_mengubah_kamar_menjadi_terisi(
    manajemen_kamar, manajemen_reservasi
):
    kamar = manajemen_kamar.cari_kamar("101")
    assert kamar.get_status() == "Tersedia"

    manajemen_reservasi.check_in("R001")

    assert manajemen_reservasi.cari_reservasi("R001").get_status() == "Check-in"
    assert kamar.get_status() == "Terisi"


# TEST CASE 2: PEMBATALAN TIDAK MENGUBAH STATUS KAMAR
def test_pembatalan_tidak_mengubah_status_kamar(
    manajemen_kamar, manajemen_reservasi
):
    manajemen_reservasi.batalkan_reservasi("R002")

    assert manajemen_reservasi.cari_reservasi("R002").get_status() == "Dibatalkan"
    assert manajemen_kamar.cari_kamar("102").get_status() == "Tersedia"


# TEST CASE 3: CHECK-OUT MENGEMBALIKAN STATUS KAMAR MENJADI TERSEDIA
def test_check_out_mengubah_kamar_menjadi_tersedia(
    manajemen_kamar, manajemen_reservasi
):
    kamar = manajemen_kamar.cari_kamar("101")
    manajemen_reservasi.check_in("R001")
    assert kamar.get_status() == "Terisi"

    bayar_dan_check_out(manajemen_reservasi)

    assert manajemen_reservasi.cari_reservasi("R001").get_status() == "Selesai"
    assert kamar.get_status() == "Tersedia"


# TEST CASE 4: RIWAYAT MENCATAT SETIAP PERUBAHAN STATUS SECARA BERURUTAN
def test_riwayat_mencatat_setiap_perubahan_status(manajemen_reservasi):
    assert manajemen_reservasi.tampilkan_riwayat_aktivitas() == (
        "Belum ada riwayat aktivitas!"
    )

    manajemen_reservasi.check_in("R001")
    manajemen_reservasi.batalkan_reservasi("R002")
    bayar_dan_check_out(manajemen_reservasi)

    assert manajemen_reservasi.tampilkan_riwayat_aktivitas() == (
        f"[{CHECK_IN}] R001 (Kamar 101): Dipesan -> Check-in\n"
        f"[{CHECK_IN}] R002 (Kamar 102): Dipesan -> Dibatalkan\n"
        f"[{CHECK_OUT}] R001 (Kamar 101): Check-in -> Selesai"
    )


# TEST CASE 5: OBJEK YANG BUKAN OBSERVER DITOLAK
def test_attach_bukan_observer_ditolak(manajemen_reservasi):
    reservasi = manajemen_reservasi.cari_reservasi("R001")

    with pytest.raises(ValueError, match="Observer tidak valid!"):
        reservasi.attach("bukan observer")
