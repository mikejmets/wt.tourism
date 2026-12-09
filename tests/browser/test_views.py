from plone import api
from plone.app.testing import logout
from plone.namedfile.file import NamedBlobImage
from wt.tourism.browser.views import format_amount

import base64
import pytest


# A 1x1 PNG, enough for Plone to make image scales.
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


@pytest.fixture
def tours(portal):
    with api.env.adopt_roles(["Manager"]):
        folder = api.content.create(container=portal, type="Folder", title="Tours")
        api.content.create(
            container=folder,
            type="Tour",
            title="Winelands Tour",
            summary="Stellenbosch and Franschhoek.",
            duration="Full day",
            prices=[{"label": "Full day", "amount": 1700}],
            highlights=["Wine tasting"],
            faqs=[{"question": "Can we buy wine?", "answer": "Yes."}],
        )
        api.content.create(container=folder, type="Document", title="Not a tour")
    return folder


@pytest.fixture
def configured(portal):
    api.portal.set_registry_record("wt.tourism.currency_symbol", "R")
    api.portal.set_registry_record("wt.tourism.booking_whatsapp", "+27 68 956 5342")
    api.portal.set_registry_record(
        "wt.tourism.booking_message", "Hi, I'd like to book the {tour}."
    )
    api.portal.set_registry_record("wt.tourism.availability_url", "/availability")
    api.portal.set_registry_record(
        "wt.tourism.booking_text", "Call +27 68 956 5342\n\nor email us"
    )
    api.portal.set_registry_record(
        "wt.tourism.default_pickup_note", "Free pickup in the CBD."
    )


def test_format_amount():
    assert format_amount(2200, "R") == "R2 200"
    assert format_amount(950) == "950"
    assert format_amount(None, "R") == ""


class TestTourView:
    def test_renders(self, portal, tours, configured, http_request):
        tour = tours["winelands-tour"]
        html = tour.restrictedTraverse("@@view")()
        assert "Stellenbosch and Franschhoek." in html
        assert "R2 200" not in html
        assert "R1 700" in html
        assert "Wine tasting" in html
        assert "Can we buy wine?" in html
        assert "Free pickup in the CBD." in html

    def test_whatsapp_link(self, tours, configured):
        view = tours["winelands-tour"].restrictedTraverse("@@view")
        assert view.whatsapp_url() == (
            "https://wa.me/27689565342?text=Hi%2C%20I%27d%20like%20to%20book%20the%20Winelands%20Tour."
        )
        assert view.booking_lines() == ["Call +27 68 956 5342", "or email us"]

    def test_booking_box_without_settings(self, tours):
        tour = tours["winelands-tour"]
        html = tour.restrictedTraverse("@@view")()
        assert "Book on WhatsApp" not in html
        assert "Check availability" not in html
        assert f"contact-info?form.widgets.tour={tour.UID()}" in html

    def test_own_pickup_note_wins(self, tours, configured):
        tour = tours["winelands-tour"]
        tour.pickup_note = "We collect you from Stellenbosch."
        view = tour.restrictedTraverse("@@view")
        assert view.pickup_note() == "We collect you from Stellenbosch."


class TestTourPhotos:
    @pytest.fixture
    def published_tour(self, tours):
        tour = tours["winelands-tour"]
        with api.env.adopt_roles(["Manager"]):
            api.content.transition(obj=tours, to_state="published")
            api.content.transition(obj=tour, to_state="published")
            api.content.create(
                container=tour,
                type="Image",
                id="vines.png",
                title="Vines",
                description="Vineyards below the mountains",
                image=NamedBlobImage(data=PNG, filename="vines.png"),
            )
        return tour

    def test_gallery_for_anonymous(self, published_tour):
        logout()
        view = published_tour.restrictedTraverse("@@view")
        photos = view.photos()
        assert len(photos) == 1
        assert photos[0]["url"].endswith("/vines.png/@@images/image/huge")
        html = view()
        assert "Photos from the tour" in html
        assert 'alt="Vineyards below the mountains"' in html


class TestTourListing:
    def test_lists_tours_only(self, tours, configured):
        view = tours.restrictedTraverse("@@tour_listing")
        found = view.tours()
        assert [t["title"] for t in found] == ["Winelands Tour"]
        assert found[0]["from_price"] == "R1 700"
        html = view()
        assert "Winelands Tour" in html
        assert html.count('class="wt-tour-card"') == 1

    def test_offered_as_folder_display(self, portal):
        fti = portal.portal_types["Folder"]
        assert "tour_listing" in fti.view_methods

    def test_collection(self, portal, tours):
        with api.env.adopt_roles(["Manager"]):
            collection = api.content.create(
                container=portal,
                type="Collection",
                title="All tours",
                query=[
                    {
                        "i": "portal_type",
                        "o": "plone.app.querystring.operation.selection.any",
                        "v": ["Tour"],
                    }
                ],
            )
        view = collection.restrictedTraverse("@@tour_listing")
        assert [t["title"] for t in view.tours()] == ["Winelands Tour"]


class TestControlPanel:
    def test_registered(self, portal):
        actions = [
            a.getAction(portal)["id"] for a in portal.portal_controlpanel.listActions()
        ]
        assert "wt-tourism-settings" in actions

    def test_form_renders(self, portal, http_request):
        with api.env.adopt_roles(["Manager"]):
            html = portal.restrictedTraverse("@@tourism-settings")()
        assert "WhatsApp number for bookings" in html
