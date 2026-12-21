"""Validate hypothetical adjustments shared by crop screening and map layers."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

SatelliteIndex = Literal["NDVI", "EVI", "NDMI", "SAVI"]


class PHShift(BaseModel):
    factor: Literal["ph"]
    value: float = Field(ge=-14, le=14)


class TemperatureShift(BaseModel):
    factor: Literal["temperature"]
    value: float = Field(ge=-30, le=30)


class IrrigationScenario(BaseModel):
    factor: Literal["irrigation"]
    value: int = Field(ge=0, le=100000)


class IndexShift(BaseModel):
    factor: SatelliteIndex
    value: float = Field(ge=-2, le=2)


class TextureFitScenario(BaseModel):
    factor: Literal["texture"]
    value: float = Field(ge=0, le=100)


class SalinityScenario(BaseModel):
    factor: Literal["salinity"]
    value: float = Field(ge=0, le=100)


class LandCoverScenario(BaseModel):
    factor: Literal["land_cover"]
    value: float = Field(ge=0, le=1)


class SoilMoistureScenario(BaseModel):
    factor: Literal["soil_moisture"]
    value: float = Field(ge=0, le=1)


class PrecipitationScenario(BaseModel):
    factor: Literal["precipitation"]
    value: float = Field(ge=0, le=10000)


class RadiationScenario(BaseModel):
    factor: Literal["radiation"]
    value: float = Field(ge=-30, le=30)


class ElevationScenario(BaseModel):
    factor: Literal["elevation"]
    value: float = Field(ge=-100, le=9000)


class SlopeScenario(BaseModel):
    factor: Literal["slope"]
    value: float = Field(ge=0, le=90)


class LSTScenario(BaseModel):
    factor: Literal["lst"]
    value: float = Field(ge=-50, le=80)


class ActualEvapotranspirationScenario(BaseModel):
    factor: Literal["actual_evapotranspiration"]
    value: float = Field(ge=0, le=10000)


Scenario = Annotated[
    PHShift
    | TemperatureShift
    | IrrigationScenario
    | IndexShift
    | TextureFitScenario
    | SalinityScenario
    | LandCoverScenario
    | SoilMoistureScenario
    | PrecipitationScenario
    | RadiationScenario
    | ElevationScenario
    | SlopeScenario
    | LSTScenario
    | ActualEvapotranspirationScenario,
    Field(discriminator="factor"),
]


class ScenarioGroup(BaseModel):
    adjustments: list[Scenario] = Field(min_length=1, max_length=14)

    @field_validator("adjustments")
    @classmethod
    def distinct_factors(cls, adjustments):
        if len({item.factor for item in adjustments}) != len(adjustments):
            raise ValueError("Each What if factor can be adjusted once.")
        return adjustments


ScenarioInput = Scenario | ScenarioGroup


def scenario_adjustments(scenario):
    """Normalize single-factor and combined inputs for calculation."""
    if scenario is None:
        return {}
    items = scenario.adjustments if isinstance(scenario, ScenarioGroup) else [scenario]
    return {item.factor: item.value for item in items}
