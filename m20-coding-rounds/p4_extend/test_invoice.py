import pytest
from invoice import old_total, total
LINES = [{"qty": 2, "unit_price": 1000}, {"qty": 1, "unit_price": 500, "discount": 10, "gst_rate": 5}, {"qty": 3, "unit_price": 100, "gst_rate": 0}]


def test_old_behaviour_kept(): assert old_total(LINES) == 2750.0
def test_gst_per_line(): assert total(LINES) == {"subtotal": 2750.0, "gst": 382.5, "total": 3132.5}
def test_bad_rate():
    with pytest.raises(ValueError): total([{"qty": 1, "unit_price": 100, "gst_rate": 7}])


def test_old_slab_rejected():
    with pytest.raises(ValueError): total([{"qty": 1, "unit_price": 100, "gst_rate": 12}])
