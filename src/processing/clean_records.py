
import pandas as pd


def separate_valid_records(
    df: pd.DataFrame,
    validation_masks: list[pd.Series],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Separate valid and invalid records using row-level validation masks.

    Each mask must contain True for records that failed a validation rule.
    """

    if not validation_masks:
        return df.copy(), df.iloc[0:0].copy()

    combined_invalid_mask = pd.Series(
        False,
        index=df.index,
    )

    for mask in validation_masks:
        if not mask.index.equals(df.index):
            raise ValueError(
                "Validation mask index does not match input DataFrame."
            )

        combined_invalid_mask |= mask.astype("boolean").fillna(False).astype(bool)

    valid_records = df.loc[~combined_invalid_mask].copy()
    invalid_records = df.loc[combined_invalid_mask].copy()

    return valid_records, invalid_records
