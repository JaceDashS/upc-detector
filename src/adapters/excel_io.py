from pathlib import Path
import pandas as pd
from typing import List

from src.core.normalizer import normalize_upc


def import_upcs(path: Path, allow_alnum: bool = True, column: int | str = 0) -> List[str]:
    path = Path(path)
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path, dtype=str, header=0)
    else:
        df = pd.read_excel(path, dtype=str, header=0)

    if isinstance(column, int):
        series = df.iloc[:, column]
    else:
        series = df[column]

    upcs = []
    for v in series.dropna().astype(str).tolist():
        norm = normalize_upc(v, allow_alnum=allow_alnum)
        if norm:
            upcs.append(norm)
    return upcs
