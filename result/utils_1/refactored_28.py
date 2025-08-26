import csv
import json
from dataclasses import dataclass, asdict
from typing import Optional, List

@dataclass
class InputExample:
    """
    A single training/test example for simple sequence classification.
    """
    guid: str
    text_a: str
    text_b: Optional[str] = None
    label: Optional[str] = None

    def __repr__(self):
        return self.to_json_string()

    def to_dict(self):
        """Serializes this instance to a Python dictionary."""
        return asdict(self)

    def to_json_string(self):
        """Serializes this instance to a JSON string."""
        return json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n"

@dataclass
class InputFeatures:
    """
    A single set of features of data.
    """
    input_ids: List[int]
    attention_mask: List[int]
    token_type_ids: List[int]
    input_len: int
    label: Optional[str]

    def __repr__(self):
        return self.to_json_string()

    def to_dict(self):
        """Serializes this instance to a Python dictionary."""
        return asdict(self)

    def to_json_string(self):
        """Serializes this instance to a JSON string."""
        return json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n"

class DataProcessor:
    """Base class for data converters for sequence classification data sets."""

    def get_train_examples(self, data_dir):
        """Gets a collection of `InputExample`s for the train set."""
        raise NotImplementedError()

    def get_dev_examples(self, data_dir):
        """Gets a collection of `InputExample`s for the dev set."""
        raise NotImplementedError()

    def get_labels(self):
        """Gets the list of labels for this data set."""
        raise NotImplementedError()

    @classmethod
    def _read_tsv(cls, input_file, quotechar=None):
        """Reads a tab separated value file."""
        with open(input_file, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f, delimiter="\t", quotechar=quotechar)
            return list(reader)

    @classmethod
    def _read_txt(cls, input_file):
        """Reads a tab separated value file."""
        with open(input_file, "r") as f:
            return [line.strip().split("_!_") for line in f]
