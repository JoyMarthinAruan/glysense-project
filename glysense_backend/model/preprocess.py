def umur_ke_kategori(umur_tahun: int) -> int:
    """Kategori usia BRFSS: 1 = 18-24, 2 = 25-29, ..., 12 = 75-79, 13 = 80+."""
    if umur_tahun < 18:
        raise ValueError("Umur minimal 18 tahun")
    if umur_tahun <= 24:
        return 1
    return min(2 + (umur_tahun - 25) // 5, 13)


def hitung_bmi(tinggi_cm: float, berat_kg: float) -> float:
    tinggi_m = tinggi_cm / 100
    return round(berat_kg / (tinggi_m ** 2), 1)
