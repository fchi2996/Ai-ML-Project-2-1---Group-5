import csv
import math
import os
import re
import time
from typing import Any, Dict, List, Optional


from mlagents.trainers.settings import RunOptions, ScheduleType
from mlagents.trainers.stats import StatsSummary, StatsWriter
from mlagents_envs import logging_util

logger = logging_util.get_logger(__name__)

REWARD = "Environment/Cumulative Reward"
EXTRINSIC = "Policy/Extrinsic Reward"
LEARNING_RATE = "Policy/Learning Rate"
EPSILON = "Policy/Epsilon"
BETA = "Policy/Beta"

# importamt! the order of columns is fixed (13 col) + 7 from yaml + complexity
COLUMNS = [
    "Step",
    "Losses/Policy Loss",
    "Losses/Value Loss",
    LEARNING_RATE,
    EPSILON,
    BETA,
    "Policy/Entropy",
    "Environment/Episode Length",
    "Trainer Step",
    "Policy/Extrinsic Value Estimate",
    REWARD,
    EXTRINSIC,
    "Is Training",
]


class CSVWriter(StatsWriter):
    # no data -> Nan!!

    def __init__(self, base_dir: str, run_options: Optional[RunOptions] = None):
        self.base_dir = base_dir
        self.run_options = run_options
        self._pending: Dict[str, List[List[Any]]] = {}
        os.makedirs(base_dir, exist_ok=True)

    def write_stats(
        self, category: str, values: Dict[str, StatsSummary], step: int
    ) -> None:
        try:
            if category not in self._pending:
                self._pending[category] = []
                self._set_aside_other_layout(category)

            row = {k: self._value(v) for k, v in values.items() if k in COLUMNS}
            row["Trainer Step"] = (
                self._value(values["Step"]) if "Step" in values else step
            )
            row["Step"] = step
            row.setdefault("Is Training", 1.0)
            for key, value in self._scheduled(category, step).items():
                if math.isnan(row.get(key, math.nan)):
                    row[key] = value

            needed = (REWARD, EXTRINSIC, LEARNING_RATE, EPSILON, BETA)
            missing = [k for k in needed if math.isnan(row.get(k, math.nan))]
            if missing:
                raise ValueError(f"missing {missing}")

            self._pending[category].append([row.get(c, math.nan) for c in COLUMNS])
            self._flush(category)
        except Exception as error:
            logger.warning(f"CSV problem at step {step} ({category}): {error}")

    @staticmethod
    def _value(summary: StatsSummary) -> float:
        return float(getattr(summary, "aggregated_value", summary.mean))

    def _scheduled(self, category: str, step: int) -> Dict[str, float]:
        behaviors = getattr(self.run_options, "behaviors", None) or {}
        name = category.split("?")[0]
        if name not in behaviors:
            return {}
        settings = behaviors[name]
        params = settings.hyperparameters
        result = {}
        for column, attribute, minimum in (
            (LEARNING_RATE, "learning_rate", 1e-10),
            (EPSILON, "epsilon", 0.1),
            (BETA, "beta", 1e-5),
        ):
            initial = getattr(params, attribute, None)
            if initial is None:
                continue
            value = float(initial)
            if getattr(params, f"{attribute}_schedule", None) == ScheduleType.LINEAR:
                left = 1 - min(step, settings.max_steps) / settings.max_steps
                value = (value - minimum) * left + minimum
            result[column] = value
        return result

    def _path(self, category: str) -> str:
        forbidden = r'[<>:"/\\|?*]' if os.name == "nt" else "/"
        return os.path.join(self.base_dir, re.sub(forbidden, "_", category) + ".csv")

    def _set_aside_other_layout(self, category: str) -> None:
        path = self._path(category)
        if not os.path.isfile(path):
            return
        with open(path, newline="", encoding="utf-8") as f:
            header = next(csv.reader(f), None)
        if header is not None and header != COLUMNS:
            backup = f"{path}.{time.strftime('%Y%m%d_%H%M%S')}.bak"
            os.replace(path, backup)

    def _flush(self, category: str) -> None:
        rows = self._pending[category]
        if not rows:
            return
        path = self._path(category)
        with open(path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if f.tell() == 0:
                writer.writerow(COLUMNS)
            writer.writerows(rows)
        rows.clear()


def get_csv_writer(run_options: RunOptions) -> List[StatsWriter]:
    base_dir = os.path.join("results", "csv_output")
    return [CSVWriter(base_dir=base_dir, run_options=run_options)]
