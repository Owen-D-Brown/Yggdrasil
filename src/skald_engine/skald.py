"""BERT CoNLL-2003 entity extraction for Bifrost articles."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline


MODEL_NAME = "dslim/bert-base-NER"
MODEL_DATASET = "CoNLL-2003"

MODEL_PATH = Path(__file__).resolve().parent / "models" / "conll_2003_bert_base_ner"


def entity_type(entity_group: str) -> str:
    label = entity_group.removeprefix("B-").removeprefix("I-").upper()
    return {
        "LOC": "location",
        "PER": "person",
        "ORG": "organization",
        "MISC": "miscellaneous",
    }.get(label, label.casefold())


@dataclass(frozen=True)
class Prediction:
    name: str
    entity_type: str
    score: float


@dataclass(frozen=True)
class SkaldMatch:
    prediction: Prediction
    start: int
    stop: int


class Skald:

    def __init__(self, threshold: float = 0.5) -> None:
        self.model_path = MODEL_PATH
        self.threshold = threshold
        self._extractor = self._load_extractor()

    def predict(self, text: str) -> list[SkaldMatch]:
        if not text:
            return []

        matches: list[SkaldMatch] = []
        for prd in self._extractor(text):
            if float(prd["score"]) < self.threshold:
                continue
            prediction = Prediction(
                name=str(prd["word"]),
                entity_type=entity_type(str(prd.get("entity_group", prd.get("entity", "")))),
                score=float(prd["score"]),
            )
            matches.append(SkaldMatch(prediction=prediction, start=int(prd["start"]), stop=int(prd["end"])))
        return matches

    def _load_extractor(self):
        tokenizer = AutoTokenizer.from_pretrained(self.model_path, local_files_only=True)
        model = AutoModelForTokenClassification.from_pretrained(self.model_path, local_files_only=True)
        return pipeline(
            "token-classification",
            model=model,
            tokenizer=tokenizer,
            aggregation_strategy="first",
            device=-1,
        )
