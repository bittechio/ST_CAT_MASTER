import pandas as pd
import io
from datetime import datetime
from typing import Tuple, List, Dict
from django.core.exceptions import ValidationError

class FileProcessor:
    REQUIRED_COLUMNS = [
        'Service Location',
        'Entry Date',
        'Subject',
        'Entry',
        'Author',
        'Private'
    ]

    STRIP_COLUMNS = [
        'Service Location',
        'Subject',
        'Entry',
        'Author',
        'Private'
    ]

    # Expected date formats
    DATE_FORMATS = [
        '%m/%d/%Y %I:%M %p',  # 10/24/2025 12:49 PM
        '%m/%d/%Y %H:%M',      # 10/24/2025 13:49
        '%Y-%m-%d %H:%M:%S',   # 2025-10-24 13:49:00
    ]

    @staticmethod
    def read_file(file) -> pd.DataFrame:
        """Read CSV or Excel file and return DataFrame"""
        file_name = file.name.lower()

        try:
            if file_name.endswith('.csv'):
                df = pd.read_csv(file, encoding='utf-8')
            elif file_name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file, engine='openpyxl' if file_name.endswith('.xlsx') else 'xlrd')
            else:
                raise ValidationError("Unsupported file format. Please upload CSV, XLS, or XLSX.")

            return df
        except Exception as e:
            raise ValidationError(f"Error reading file: {str(e)}")

    @classmethod
    def validate_columns(cls, df: pd.DataFrame) -> None:
        """Validate that all required columns are present"""
        df_columns = df.columns.str.strip().tolist()
        missing_columns = [col for col in cls.REQUIRED_COLUMNS if col not in df_columns]

        if missing_columns:
            raise ValidationError(
                f"Missing required columns: {', '.join(missing_columns)}. "
                f"Required columns are: {', '.join(cls.REQUIRED_COLUMNS)}"
            )

    @classmethod
    def strip_whitespace(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Strip extra whitespace from specified columns"""
        for col in cls.STRIP_COLUMNS:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        return df

    @classmethod
    def parse_date(cls, date_value) -> datetime:
        """Parse date with multiple format attempts"""
        if pd.isna(date_value):
            raise ValueError("Date value is empty")

        date_str = str(date_value).strip()

        for date_format in cls.DATE_FORMATS:
            try:
                return datetime.strptime(date_str, date_format)
            except ValueError:
                continue

        # If no format matches, raise error
        raise ValueError(
            f"Date '{date_str}' does not match expected format (e.g., '10/24/2025 12:49 PM')"
        )

    @classmethod
    def validate_dates(cls, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
        """Validate and parse dates, return errors if any"""
        errors = []
        valid_rows = []

        for idx, row in df.iterrows():
            try:
                parsed_date = cls.parse_date(row['Entry Date'])
                row_dict = row.to_dict()
                row_dict['Entry Date'] = parsed_date
                valid_rows.append(row_dict)
            except ValueError as e:
                errors.append({
                    'row': idx + 2,  # +2 because of 0-index and header row
                    'error': str(e)
                })

        return valid_rows, errors

    @classmethod
    def parse_boolean(cls, value) -> bool:
        """Parse boolean values from various formats"""
        if pd.isna(value):
            return False

        str_value = str(value).strip().lower()
        return str_value in ['true', '1', 'yes', 'y']

    @classmethod
    def process_file(cls, file) -> Tuple[List[Dict], List[str]]:
        """
        Main processing function that orchestrates all validations
        Returns: (valid_data, errors)
        """
        errors = []

        try:
            # Step 1: Read file
            df = cls.read_file(file)

            if df.empty:
                return [], ["The uploaded file is empty."]

            # Step 2: Strip column names
            df.columns = df.columns.str.strip()

            # Step 3: Validate required columns
            cls.validate_columns(df)

            # Step 4: Strip whitespace from data
            df = cls.strip_whitespace(df)

            # Step 5: Remove completely empty rows
            df = df.dropna(how='all')

            # Step 6: Validate and parse dates
            valid_rows, date_errors = cls.validate_dates(df)

            if date_errors:
                error_messages = [
                    f"Row {err['row']}: {err['error']}" for err in date_errors
                ]
                errors.extend(error_messages)

            # Step 7: Process boolean values
            for row in valid_rows:
                row['Private'] = cls.parse_boolean(row['Private'])

            return valid_rows, errors

        except ValidationError as e:
            return [], [str(e)]
        except Exception as e:
            return [], [f"Unexpected error processing file: {str(e)}"]
