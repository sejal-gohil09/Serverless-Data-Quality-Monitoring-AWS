
import pandas as pd
import pytest

from src.processing.clean_records import separate_valid_records


def test_separates_valid_and_invalid_records():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002, 1003, 1004],
        "amount": [100, -50, 200, -20],
    })

    invalid_mask = pd.Series(
        [False, True, False, True],
        index=df.index,
    )

    valid, invalid = separate_valid_records(df, [invalid_mask])

    assert valid["transaction_id"].tolist() == [1001, 1003]
    assert invalid["transaction_id"].tolist() == [1002, 1004]


def test_combines_multiple_validation_masks():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002, 1003, 1004],
    })

    null_mask = pd.Series(
        [False, True, False, False],
        index=df.index,
    )

    duplicate_mask = pd.Series(
        [False, False, True, False],
        index=df.index,
    )

    valid, invalid = separate_valid_records(
        df,
        [null_mask, duplicate_mask],
    )

    assert valid["transaction_id"].tolist() == [1001, 1004]
    assert invalid["transaction_id"].tolist() == [1002, 1003]


def test_empty_validation_masks_return_all_records_as_valid():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002],
    })

    valid, invalid = separate_valid_records(df, [])

    assert len(valid) == 2
    assert invalid.empty


def test_rejects_mismatched_mask_index():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002],
    })

    invalid_mask = pd.Series(
        [False, True],
        index=[10, 11],
    )

    with pytest.raises(ValueError, match="index does not match"):
        separate_valid_records(df, [invalid_mask])


def test_missing_mask_values_are_treated_as_false():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002, 1003],
    })

    invalid_mask = pd.Series(
        [False, True, None],
        index=df.index,
    )

    valid, invalid = separate_valid_records(df, [invalid_mask])

    assert valid["transaction_id"].tolist() == [1001, 1003]
    assert invalid["transaction_id"].tolist() == [1002]
