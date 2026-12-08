from plone import api
from plone.api.exc import InvalidParameterError
from plone.dexterity.interfaces import IDexterityFTI
from wt.tourism.content.tour import ITour
from zope.component import queryUtility

import pytest


@pytest.fixture
def tour(portal):
    with api.env.adopt_roles(["Manager"]):
        return api.content.create(
            container=portal,
            type="Tour",
            title="Cape Peninsula Tour",
            summary="Cape Point and the penguins.",
            duration="Full day, 8–9 hours",
            prices=[
                {"label": "Full day", "amount": 2200, "note": None},
                {"label": "Half day", "amount": 1500, "note": "pp, min. 2"},
            ],
            highlights=["Cape Point", "Boulders Beach"],
            faqs=[{"question": "Fees included?", "answer": "No."}],
        )


class TestTourType:
    def test_fti(self, portal):
        fti = queryUtility(IDexterityFTI, name="Tour")
        assert fti is not None
        assert fti.allowed_content_types == ("Image",)
        assert "plone.leadimage" in fti.behaviors
        assert "plone.richtext" in fti.behaviors

    def test_shown_in_navigation(self, portal):
        assert "Tour" in api.portal.get_registry_record("plone.displayed_types")

    def test_create(self, tour):
        assert ITour.providedBy(tour)
        assert tour.getId() == "cape-peninsula-tour"
        assert tour.highlights == ["Cape Point", "Boulders Beach"]

    def test_from_price(self, tour):
        assert tour.from_price == 1500

    def test_from_price_without_prices(self, portal):
        with api.env.adopt_roles(["Manager"]):
            tour = api.content.create(container=portal, type="Tour", title="No prices")
        assert tour.from_price is None

    def test_images_allowed_inside(self, tour):
        with api.env.adopt_roles(["Manager"]):
            image = api.content.create(container=tour, type="Image", title="Penguins")
        assert image.aq_parent is tour

    def test_only_images_inside(self, tour):
        with api.env.adopt_roles(["Manager"]), pytest.raises(InvalidParameterError):
            api.content.create(container=tour, type="Document", title="Not allowed")

    def test_contributor_can_add(self, portal):
        roles = [
            r["name"]
            for r in portal.rolesOfPermission("wt.tourism: Add Tour")
            if r["selected"]
        ]
        assert "Contributor" in roles
