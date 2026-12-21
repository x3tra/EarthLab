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


Scenario = Annotated[
    PHShift | TemperatureShift | IrrigationScenario | IndexShift,
    Field(discriminator="factor"),
]


class ScenarioGroup(BaseModel):
    adjustments: list[Scenario] = Field(min_length=1, max_length=7)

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
