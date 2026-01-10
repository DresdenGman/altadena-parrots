"""Declination sanity checks against the published WMM2025 model."""
import datetime as dt

import pytest

from altadena_parrots import declination_deg, magnetic_to_true, decimal_year

PASADENA_CITY_HALL = (34.1478, -118.1445)


def test_pasadena_declination_is_about_11_east():
    d = declination_deg(*PASADENA_CITY_HALL, dt.date(2026, 12, 15))
    # NOAA's calculator gives ~11.3 E for Pasadena in late 2026; the old
    # rule of thumb "11.5" is close but not exact.
    assert 11.0 < d < 11.6


def test_declination_decreases_slowly_with_time():
    d25 = declination_deg(*PASADENA_CITY_HALL, 2025.5)
    d29 = declination_deg(*PASADENA_CITY_HALL, 2029.5)
    assert -1.0 < d29 - d25 < 0.0


def test_magnetic_to_true_wraps():
    assert magnetic_to_true(355.0, 11.3) == pytest.approx(6.3)
    assert magnetic_to_true(0.0, 11.3) == pytest.approx(11.3)
    assert magnetic_to_true(10.0, -12.0) == pytest.approx(358.0)


def test_decimal_year():
    assert decimal_year(dt.date(2026, 1, 1)) == 2026.0
    assert 2026.99 < decimal_year(dt.date(2026, 12, 31)) < 2027.0
