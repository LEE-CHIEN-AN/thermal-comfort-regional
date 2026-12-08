"""Parallel regional grouping schemes.

每個方案回答同一個問題（同樣室溫下，不同地區覺得偏暖的機率是否不同），只是切法不同。
所有方案共用同一套流程與推論規則；選用與限制說明見 reports/README.md。
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Scheme:
    key: str
    label: str
    column: str
    order: tuple[str, ...]
    # (group, reference)：差值一律為 group − reference
    contrasts: tuple[tuple[str, str], ...]
    rationale: str

    def assign(self, frame: pd.DataFrame) -> pd.DataFrame:
        """回傳加上 `group` 欄的副本，只保留本方案定義的組別。"""
        values = frame[self.column]
        if self.key == "continent":
            values = values.str.strip().str.title()
        out = frame.assign(group=values)
        return out.loc[out.group.isin(self.order)].copy()


_TERRAINS = ("Hills", "Mountains", "Plains")

SCHEMES: dict[str, Scheme] = {
    "continent": Scheme(
        key="continent",
        label="方案 A：洲別",
        column="continent",
        order=("Asia", "Europe", "Americas", "Oceania", "Africa"),
        contrasts=(("Europe", "Asia"), ("Americas", "Asia"), ("Oceania", "Asia"), ("Africa", "Asia")),
        rationale="直接對應原研究問題與政策故事（亞洲各國的冷氣下限）；以亞洲為參考組。",
    ),
    "latitude_terrain": Scheme(
        key="latitude_terrain",
        label="方案 B：緯度帶 × 地形",
        column="region",
        order=tuple(f"{band} / {terrain}" for terrain in _TERRAINS for band in ("Temperate", "Tropical")),
        contrasts=tuple((f"Tropical / {t}", f"Temperate / {t}") for t in _TERRAINS),
        rationale="依調查地點的地理條件分組而非國家；同一地形內比較熱帶與溫帶。",
    ),
    "latitude": Scheme(
        key="latitude",
        label="方案 B′：緯度帶（合併地形）",
        column="latitude_band",
        order=("Temperate", "Tropical"),
        contrasts=(("Tropical", "Temperate"),),
        rationale="合併地形後每組研究數最多，研究層級推論最穩定；緯度帶為粗略的氣候代理。",
    ),
    "climate": Scheme(
        key="climate",
        label="方案 C：Köppen 氣候主類",
        column="koppen_main",
        order=("C", "A", "B", "D"),
        contrasts=(("A", "C"), ("B", "C"), ("D", "C")),
        rationale="依 ASHRAE 氣候標籤對照 Köppen 主類（A 熱帶、B 乾燥、C 溫帶、D 冷溫帶），以溫帶為參考組；細類多只有 1 篇研究，不做推論。",
    ),
}
