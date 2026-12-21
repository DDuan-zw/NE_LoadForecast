"""Every contract enforces the same basic rules: hourly timestamps, and zones inside their BA."""

import pandas as pd
import pandera.errors as pe
import pytest

from ne_loadforecast.contracts import EiaRegionSchema, LoadForecastSchema

TS = pd.Timestamp("2025-01-01 05:00", tz="UTC")


def eia_region(ts: pd.Timestamp) -> pd.DataFrame:
    return pd.DataFrame(
        {"ts_utc": [ts], "ba": ["ISNE"], "type": ["D"], "value_mw": [12000.0], "source": ["x"]}
    )


def load_forecast(ba: str, area: str) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "issue_date": [pd.Timestamp("2025-01-01")],
            "ts_utc": [TS],
            "ba": [ba],
            "area": [area],
            "forecast_mw": [5000.0],
            "source": ["x"],
        }
    )


def test_eia_region_accepts_hourly_rows() -> None:
    EiaRegionSchema.validate(eia_region(TS))


def test_eia_region_rejects_off_the_hour_timestamps() -> None:
    with pytest.raises(pe.SchemaError):
        EiaRegionSchema.validate(eia_region(TS + pd.Timedelta(minutes=30)))


def test_load_forecast_accepts_zone_in_its_ba() -> None:
    LoadForecastSchema.validate(load_forecast("NYIS", "NYIS.J"))


def test_load_forecast_rejects_zone_outside_its_ba() -> None:
    with pytest.raises(pe.SchemaError):
        LoadForecastSchema.validate(load_forecast("ISNE", "NYIS.J"))
