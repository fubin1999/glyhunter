import pandas as pd
import pytest
from typing import NamedTuple
from pandas.testing import assert_frame_equal

from glyhunter.database import Database
from glyhunter.mass_list import MassList, Peak
from glyhunter.search import MassListSearcher, search_one


class MockResult(NamedTuple):
    mz: float
    charge: int
    charge_carrier: str
    comp: str

    def __str__(self):
        return self.comp


class MockSearcher:
    def search(self, mz, tol):
        return [MockResult(mz, 1, "Na+", "HexNAc(2)Hex(5)NeuAc(1)")]

    def search_closest(self, mz, tol):
        return MockResult(mz, 1, "Na+", "HexNAc(2)Hex(5)NeuAc(1)")


@pytest.fixture
def searcher():
    searcher = MockSearcher()
    return MassListSearcher(searcher, mz_tol=10, all_candidates=False)


@pytest.fixture
def searcher_all_candi():
    searcher = MockSearcher()
    return MassListSearcher(searcher, mz_tol=10, all_candidates=True)


def test_run(searcher):
    _test_run(searcher)


def test_run_all_candi(searcher_all_candi):
    _test_run(searcher_all_candi)


def _test_run(searcher):
    mass_list = [Peak(1000.0, 1001.0, 1e5, 1e5, 10.0)]
    result = searcher.run(mass_list)
    expected_data = {
        "glycan": ["HexNAc(2)Hex(5)NeuAc(1)"],
        "raw_mz": [1000.0],
        "calibrated_mz": [1001.0],
        "theoretical_mz": [1001.0],
        "intensity": [1e5],
        "area": [1e5],
        "sn": [10.0],
        "charge_carrier": ["Na+"],
        "delta": [0.0],
        "ppm": [0.0],
    }
    expected = pd.DataFrame(expected_data)
    assert_frame_equal(result, expected)

@pytest.mark.parametrize(
    ("errors", "expected_ppm", "expected_area"),
    [
        ((-20.0, 2.0), 2.0, 200.0),
        ((-2.004, -2.001), -2.0, 200.0),
        ((-2.0, -2.0), -2.0, 100.0),
    ],
)
def test_search_one_keeps_closest_peak_for_each_ion(
    tmp_path, errors, expected_ppm, expected_area
):
    byonic = tmp_path / "glycans.byonic"
    byonic.write_text("A(1)B(2) % 15.0\n")
    database = Database.from_byonic(byonic)
    theoretical_mz = database.data[0].mz
    raw_mz = [theoretical_mz / (1 - error / 1e6) for error in errors]
    spectrum = MassList("example", raw_mz, [10.0, 20.0], [100.0, 200.0], [8.0, 9.0])

    result = search_one(spectrum, database, mz_tol=50)

    assert result["ppm"].tolist() == [expected_ppm]
    assert result["area"].tolist() == [expected_area]
    assert search_one(spectrum, database, mz_tol=50, all_candidates=True)[
        "area"
    ].tolist() == [100.0, 200.0]


@pytest.mark.parametrize("all_candidates", [False, True])
def test_search_one_returns_empty_results_when_no_peaks_match(tmp_path, all_candidates):
    byonic = tmp_path / "glycans.byonic"
    byonic.write_text("A(1)B(2) % 15.0\n")
    database = Database.from_byonic(byonic)
    unmatched_mz = database.data[0].mz + 1.0
    spectrum = MassList("example", [unmatched_mz], [10.0], [100.0], [8.0])

    result = search_one(spectrum, database, mz_tol=10, all_candidates=all_candidates)

    assert result.empty
    assert result["delta"].dtype == result["ppm"].dtype == "float64"
