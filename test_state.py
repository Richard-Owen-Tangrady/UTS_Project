import pytest
from datetime import date

from hotel import Kamar, Tamu, Reservasi


# FIXTURE: DATA RESERVASI
@pytest.fixture
def reservasi():
    kamar = Kamar("101", "Standard", 500000)
    tamu = Tamu("T001", "Budi", "08123456789")

    return Reservasi(
        "R001",
        tamu,
        kamar,
        date(2026, 12, 20),
        date(2026, 12, 22)
    )


# TEST CASE 1: MEMBATALKAN RESERVASI
def test_batalkan_reservasi(reservasi):
    reservasi.batalkan()

    assert reservasi.get_status() == "Dibatalkan"


# TEST CASE 2: MELAKUKAN CHECK-IN
def test_mulai_check_in(reservasi):
    reservasi.izinkan_check_in()
    reservasi.mulai_check_in()

    assert reservasi.get_status() == "Check-in"


# TEST CASE 3: PEMBAYARAN DITOLAK SAAT STATUS DIPESAN
def test_pembayaran_saat_dipesan_ditolak(reservasi):
    with pytest.raises(ValueError):
        reservasi.izinkan_pembayaran()

    assert reservasi.get_status() == "Dipesan"


# TEST CASE 4: PEMBATALAN DITOLAK SAAT CHECK-IN
def test_batalkan_saat_check_in_ditolak(reservasi):
    reservasi.mulai_check_in()

    with pytest.raises(ValueError):
        reservasi.batalkan()

    assert reservasi.get_status() == "Check-in"


# TEST CASE 5: MENYELESAIKAN RESERVASI
def test_selesaikan_reservasi(reservasi):
    reservasi.mulai_check_in()
    reservasi.selesaikan()

    assert reservasi.get_status() == "Selesai"
