import pytest
from datetime import date, timedelta

from hotel import (
    ManajemenKamar,
    ManajemenTamu,
    ManajemenReservasi,
)


def siapkan_reservasi_siap_bayar():
    manajemen_kamar = ManajemenKamar()
    manajemen_tamu = ManajemenTamu()
    manajemen_reservasi = ManajemenReservasi(
        manajemen_kamar, manajemen_tamu
    )
    manajemen_tamu.tambah_tamu("Budi", "081234567890")
    tanggal_check_in = date.today() + timedelta(days=1)
    tanggal_check_out = tanggal_check_in + timedelta(days=2)
    manajemen_reservasi.tambah_reservasi(
        "T001",
        "101",
        str(tanggal_check_in),
        str(tanggal_check_out),
    )

    # Check-in harus dilakukan pada tanggal check-in.
    manajemen_reservasi.set_tanggal_sistem(str(tanggal_check_in))
    manajemen_reservasi.check_in("R001")

    # Pembayaran hanya boleh dilakukan pada tanggal check-out.
    manajemen_reservasi.set_tanggal_sistem(str(tanggal_check_out))

    return manajemen_reservasi


def test_1_pembayaran_tunai_dengan_kembalian():
    manajemen_reservasi = siapkan_reservasi_siap_bayar()
    pembayaran, hasil = manajemen_reservasi.bayar_reservasi(
        "R001", "Tunai", 1_100_000
    )
    assert hasil == 100_000
    assert pembayaran.get_status_pembayaran() == "Lunas"
    assert "Metode: Tunai" in pembayaran.get_info()
    assert "Kembalian: Rp100000" in pembayaran.get_info()

def test_2_pembayaran_transfer_sesuai_tagihan():
    manajemen_reservasi = siapkan_reservasi_siap_bayar()
    pembayaran, hasil = manajemen_reservasi.bayar_reservasi(
        "R001", "Transfer", 1_000_000, "BCA"
    )
    assert hasil == "Transfer berhasil diproses!"
    assert pembayaran.get_status_pembayaran() == "Lunas"
    assert "Metode: Transfer" in pembayaran.get_info()
    assert "Bank: BCA" in pembayaran.get_info()

def test_3_tunai_ditolak_jika_uang_kurang():
    manajemen_reservasi = siapkan_reservasi_siap_bayar()
    with pytest.raises(ValueError, match="Uang pembayaran kurang!"):
        manajemen_reservasi.bayar_reservasi(
            "R001", "Tunai", 900_000
        )
    # Pembayaran yang ditolak tidak boleh tercatat sebagai lunas.
    assert manajemen_reservasi.tampilkan_pembayaran() == (
        "Belum ada data pembayaran!"
    )

def test_4_transfer_ditolak_jika_nominal_tidak_sesuai():
    manajemen_reservasi = siapkan_reservasi_siap_bayar()
    with pytest.raises(
        ValueError,
        match="Nominal transfer harus sesuai tagihan!"
    ):
        manajemen_reservasi.bayar_reservasi(
            "R001", "Transfer", 900_000, "BCA"
        )

    # Pembayaran yang ditolak tidak boleh tercatat sebagai lunas.
    assert manajemen_reservasi.tampilkan_pembayaran() == (
        "Belum ada data pembayaran!"
    )

def test_5_manajemen_reservasi_memilih_strategi_tunai_dan_transfer():
    # Uji pilihan Tunai
    reservasi_tunai = siapkan_reservasi_siap_bayar()
    bayar_tunai, hasil_tunai = reservasi_tunai.bayar_reservasi(
        "R001", "Tunai", 1_000_000
    )

    # Uji pilihan Transfer
    reservasi_transfer = siapkan_reservasi_siap_bayar()
    bayar_transfer, hasil_transfer = reservasi_transfer.bayar_reservasi(
        "R001", "Transfer", 1_000_000, "BCA"
    )
    assert bayar_tunai.get_status_pembayaran() == "Lunas"
    assert "Metode: Tunai" in bayar_tunai.get_info()
    assert hasil_tunai == 0
    assert bayar_transfer.get_status_pembayaran() == "Lunas"
    assert "Metode: Transfer" in bayar_transfer.get_info()
    assert hasil_transfer == "Transfer berhasil diproses!"
