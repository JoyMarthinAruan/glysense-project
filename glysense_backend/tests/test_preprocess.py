import pytest
from model.preprocess import umur_ke_kategori, hitung_bmi

@pytest.mark.parametrize("umur,kat", [(18,1),(24,1),(25,2),(29,2),(30,3),(74,11),(75,12),(79,12),(80,13),(95,13)])
def test_umur(umur, kat):
    assert umur_ke_kategori(umur) == kat

def test_umur_di_bawah_18():
    with pytest.raises(ValueError):
        umur_ke_kategori(17)

def test_bmi():
    assert hitung_bmi(170, 65) == 22.5
