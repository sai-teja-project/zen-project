from zen.validation.spoken_numbers import spoken_values


def test_romanised_hindi_numbers_and_ranges():
    vals = {v for v, _ in spoken_values("aise sattar assi hazaar chali hogi")}
    assert {70000, 80000} <= vals
    assert 350000 in {v for v, _ in spoken_values("saade teen lakh")}
    assert 25000 in {v for v, _ in spoken_values("pachees hazaar ka bonus")}
    assert spoken_values("do din mein") == []          # 'do' = give/two is ambiguous in romanised Hindi
    assert {70000, 80000} <= {v for v, _ in spoken_values("सत्तर अस्सी हज़ार")}
