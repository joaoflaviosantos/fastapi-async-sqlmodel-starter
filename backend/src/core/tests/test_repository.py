# Third-Party Dependencies
import pytest
from sqlmodel import select

# Local Dependencies
from src.apps.blog.tags.models import Tag
from src.apps.blog.tags.repositories import tag_repository

pytestmark = pytest.mark.unit


def test_apply_sorting_reads_selected_columns_on_entity_select() -> None:
    stmt = tag_repository.apply_sorting(select(Tag), [("name", "asc")])

    compiled = str(stmt.compile(compile_kwargs={"literal_binds": True}))
    assert "ORDER BY blog_tag.name ASC" in compiled


def test_apply_sorting_reads_selected_columns_on_column_select() -> None:
    stmt = tag_repository.apply_sorting(select(Tag.id, Tag.name), [("name", "desc")])

    compiled = str(stmt.compile(compile_kwargs={"literal_binds": True}))
    assert "ORDER BY blog_tag.name DESC" in compiled


def test_apply_sorting_defaults_to_created_at() -> None:
    stmt = tag_repository.apply_sorting(select(Tag), None)

    compiled = str(stmt.compile(compile_kwargs={"literal_binds": True}))
    assert "ORDER BY blog_tag.created_at" in compiled


def test_apply_sorting_skips_unknown_column() -> None:
    stmt = tag_repository.apply_sorting(select(Tag), [("missing", "desc")])

    compiled = str(stmt.compile(compile_kwargs={"literal_binds": True}))
    assert "ORDER BY" not in compiled
