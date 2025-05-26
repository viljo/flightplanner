from dataclasses import dataclass
from re import I
from typing import overload
from matplotlib import axis
import numpy as np
from qgis.core import QgsPoint


class PositionView:
    def __init__(self, record):
        # Store the record as a private attribute
        object.__setattr__(self, '_record', record)

    def __getattr__(self, name):
        try:
            return self._record[name]
        except KeyError:
            raise AttributeError(f"No such attribute: {name}")

    def __setattr__(self, name, value):
        # Prevent attribute modification
        try:
            self._record[name] = value
        except KeyError:
            raise AttributeError(f"No such attribute: {name}")

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, PositionView):
            return False
        try:
            return (self.t == value.t
                    and np.allclose(self.p, value.p)
                    and np.allclose(self.a, value.a)
                    and np.allclose(self.v, value.v)
                    and np.allclose(self.r, value.r))
        except (AttributeError, ValueError):
            return False

    def __ne__(self, value: object) -> bool:
        return not self.__eq__(value)

    def __repr__(self):
        return f"""
PositionView(\
    t = {self.t},
    p = {self.p},
    a = {self.a},
    v = {self.v},
    r = {self.r}
)"""


class PositionArray:

    # Define the dtype for each record

    position_dtype = np.dtype([

        ('t', 'f8'),          # Scalar for time
        ('p', 'f8', (3, 1)),  # 3, array for position
        ('a', 'f8', (3, 1)),  # 3, array for acceleration
        ('v', 'f8', (3, 1)),  # 3, array for velocity
        ('r', 'f8', (3, 3))   # 3x3 matrix for rotation
    ])

    def __init__(self, size_or_data=None, begin: int = 0):
        """
        Initialize a PositionArray.

        Args:
            size_or_data: Either an integer specifying the size of the array,
                        or an existing numpy array/recarray to use as data.
            begin: The starting index for the array (default: 0).
        """

        if size_or_data is None:
            # Default size if nothing provided
            size = 1000
            self._arr = np.recarray(size, dtype=self.position_dtype)
        elif isinstance(size_or_data, (int, np.integer)):
            # Original behavior: create a new array of specified size
            size = size_or_data
            self._arr = np.recarray(size, dtype=self.position_dtype)
            self._mask = np.zeros(size, dtype=bool)
        elif isinstance(size_or_data, np.ndarray):
            # Initialize from existing numpy array
            if size_or_data.dtype == self.position_dtype:
                # It's already the right type
                self._arr = size_or_data.view(np.recarray)
            else:
                # Try to convert it
                try:
                    self._arr = np.array(
                        size_or_data, dtype=self.position_dtype).view(np.recarray)
                except ValueError:
                    raise ValueError(
                        "Cannot convert provided array to PositionArray format")
            self._mask = np.ones(len(size_or_data), dtype=bool)
        elif isinstance(size_or_data, list):
            # Initialize from a list of tuples/records
            try:
                arr = np.array(size_or_data, dtype=self.position_dtype)
                self._arr = arr.view(np.recarray)
                self._mask = np.ones(len(size_or_data), dtype=bool)

            except ValueError:
                raise ValueError(
                    "List items must match the PositionArray format")
        else:
            raise TypeError(
                f"Cannot initialize PositionArray with {type(size_or_data)}")

    def __getitem__(self, index) -> np.ndarray | PositionView:
        if isinstance(index, (int, np.integer)):  # Access a single row
            if index < 0:
                index += len(self)  # Negative indexing based on valid count

            if index < 0 or index >= len(self._arr):
                raise IndexError("Index out of range")

            return PositionView(self._arr[index])

        elif isinstance(index, slice):  # Access a slice
            # Get valid indices
            valid_indices = np.where(self._mask)[0]
            # Apply the slice to the valid indices
            start, stop, step = index.indices(len(valid_indices))
            selected_indices = valid_indices[start:stop:step]
            # Return a view of the selected indices
            return self._arr[selected_indices]

        elif isinstance(index, QgsPoint):
            # Access a point - you might want to implement this differently
            return self._arr[1]

        else:
            raise TypeError(f"Unsupported index type: {type(index)}")

    def __getattr__(self, name) -> np.ndarray:

        try:
            # Vectorized access: e.g., v.x returns all x values
            valid_indices = np.where(self._mask)[0]
            return self._arr[name][valid_indices]
        except ValueError:
            raise AttributeError(f"No such attribute: {name}")

    def __setitem__(self, index, value):
        if index >= len(self._arr):
            raise IndexError(
                f"Index {index} out of bounds for array of size {len(self._arr)}")
        if isinstance(value, PositionArray):
            # Get the valid data from the PositionArray
            num_records = len(value)
            # Check if we have enough space
            if index + num_records > len(self._arr):
                raise IndexError(
                    f"Not enough space to insert {num_records} records at index {index}")
            # Insert the data
            self._arr[index:index + num_records] = value._arr[:num_records]
            self._mask[index:index + num_records] = True

        elif isinstance(value, np.ndarray):
            if value.dtype == self.position_dtype:
                num_records = value.size
                # Check if we have enough space
                if index + num_records > len(self._arr):
                    raise IndexError(
                        f"Not enough space to insert {num_records} records at index {index}")
                # Insert the data
                self._arr[index:index + num_records] = value
                self._mask[index:index + num_records] = True
            else:
                # Single record
                self._arr[index] = value
                self._mask[index] = True
        else:
            self._arr[index] = value
            self._mask[index] = True

    def insert(self, index: int, position):
        self[index] = position

    def append(self, position):
        """
        Append one or more position records to the array.

        Args:
            position: A single position record, a PositionArray, or a numpy array of records

        Note:
            This method inserts the data just after the highest currently used index.
            If the array is empty, it starts at index 0.
        """
        # Find the highest used index
        if not np.any(self._mask):
            # If no data exists yet, start at index 0
            next_index = 0
        else:
            highest_used_index = np.max(np.where(self._mask)[0])
            next_index = highest_used_index + 1

        # Insert at the appropriate position
        self.insert(int(next_index), position)

    def prepend(self, position):
        """
        Prepend one or more position records to the array.

        Args:
            position: A single position record, a PositionArray, or a numpy array of records

        Note:
            This method inserts the data at the lowest available index that is 
            lower than any currently used index. If no such index exists, it will
            raise an IndexError.
        """
        # Find the lowest used index
        if not np.any(self._mask):
            # If no data exists yet, just append
            return self.append(position)

        lowest_used_index = np.min(np.where(self._mask)[0])

        # Determine how many records we need to insert
        if isinstance(position, PositionArray) or (isinstance(position, np.ndarray) and position.dtype == self.position_dtype):
            num_records = len(position)
        else:
            # Single record
            num_records = 1

        # Check if we have enough space before the lowest used index
        if lowest_used_index < num_records:
            raise IndexError(
                f"Not enough space to prepend {num_records} records. Lowest used index is {lowest_used_index}")

        # Insert at the appropriate position
        insert_index = int(lowest_used_index - num_records)
        self.insert(insert_index, position)

    def find_data_by_time(self, timestamp: float) -> PositionView | None:
        """
        Find the first row where the specified timestamp has the given value.
        Args:
            timestamp  (float): The timestamp to search for.

        Retrun:
            Optional[PotitionView]: A PositionView object containing the first matching row, or None if no matching rows are found.
        """
        return self.find_first(field_name='t', value=timestamp)

    def find_data_by_position(self, position: QgsPoint) -> PositionView | None:
        """
        Find rows where the specified field has the given value.
        Args:
            timestamp: The timestamp to search for.
        Retruns:
            Optional[PositionView]: A PositionView object containing the first matching row, or None if no matching rows are found.
        """
        p = np.array([[position.x()], [position.y()], [0]])
        if position.z() is not None:
            p[2, 0] = position.z()
        return self.find_first(field_name='p', value=position)

    def find_first(self, field_name: str, value) -> PositionView | None:
        """
        Find rows where the specified field has the given value.

        Args:
            field_name: The name of the field to search (e.g., 't', 'r').
            value: The value to match.
        Retruns:
            Optional[PositionView]: A PositionView object containing the first matching row, or None if no matching rows are found.
        """
        if field_name not in self.position_dtype.names:    # type: ignore
            raise ValueError(
                f"Field {field_name} does not exist in the dtype.")

        # Only search in valid elements
        valid_indices = np.where(self._mask)[0]
        field_data = self._arr[field_name][valid_indices]

        if np.isscalar(value):
            # Scalar field: straightforward comparison
            matching_indices = np.where(field_data == value)[0]
        else:
            # Multi-dimensional array field
            matching_indices = np.where(
                np.any(field_data == value, axis=tuple(range(1, field_data.ndim))))[0]

        if len(matching_indices) == 0:
            raise ValueError(f"No records found with {field_name}={value}")

        # Return the PositionView at the found index
        actual_index = valid_indices[matching_indices[0]]
        return PositionView(self._arr[actual_index])

    def __len__(self):
        return np.sum(self._mask)
