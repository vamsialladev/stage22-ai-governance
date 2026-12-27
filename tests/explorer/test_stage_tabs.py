"""What is particular to this explorer: the filters, and what it says about outside rules."""

from __future__ import annotations

from test_app import page, text  # noqa: F401


def test_the_inventory_can_be_filtered(page):  # noqa: F811
    page.multiselect(key="kinds").set_value(["model"]).run()
    assert not page.exception and "Showing 1 of 14 entries." in text(page)


def test_unread_standards_are_shown_as_not_read(page):  # noqa: F811
    page.multiselect(key="states").set_value(["unverified"]).run()
    shown = text(page)
    assert not page.exception and shown.count("Not read. ") == 2 and "ISO/IEC 42001" in shown
    assert "EU AI Act" not in shown and "not legal advice, legal approval or certification" in shown


def test_the_made_up_counts_are_called_made_up(page):  # noqa: F811
    assert "The test counts are made up." in page.info[0].value
    assert "The assurance verdicts come from Stage 29, which has the same author." in text(page)
