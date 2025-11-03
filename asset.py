from datetime import datetime

class Asset:
    """Represents a fixed asset and its properties."""

    def __init__(self, asset_data):
        """Initializes an Asset object from a database row."""
        self.asset_id = asset_data.asset_id
        self.name = asset_data.name
        self.acquisition_date = asset_data.acquisition_date
        self.original_value = float(asset_data.original_value)
        self.useful_life_years = asset_data.useful_life_years
        self.depreciation_method = asset_data.depreciation_method
        self.accumulated_depreciation = float(asset_data.accumulated_depreciation)
        self.current_status = asset_data.current_status
        self.location = asset_data.location

    def calculate_annual_depreciation(self):
        """Calculates the annual depreciation for the asset using the Straight-Line method."""
        if self.useful_life_years <= 0:
            return 0.0

        # Calculate annual depreciation
        annual_depreciation = self.original_value / self.useful_life_years

        # Ensure depreciation doesn't exceed the original value
        if (self.accumulated_depreciation + annual_depreciation) > self.original_value:
            annual_depreciation = self.original_value - self.accumulated_depreciation

        # Do not depreciate if already fully depreciated
        if self.accumulated_depreciation >= self.original_value:
            annual_depreciation = 0

        return annual_depreciation

    @property
    def book_value(self):
        """Calculates the current book value of the asset."""
        return self.original_value - self.accumulated_depreciation
