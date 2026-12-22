"""Reusable field types."""

from typing import Annotated

from pydantic import StringConstraints

# Strip spaces, then require at least 1 character, so "   " counts as empty.
NonEmptyName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
