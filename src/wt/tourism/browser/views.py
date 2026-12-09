"""Views for tours: the tour page and a listing of tour cards."""

from plone import api
from plone.app.contenttypes.interfaces import ICollection
from plone.registry.interfaces import IRegistry
from Products.Five.browser import BrowserView
from urllib.parse import quote
from wt.tourism.content.tour import ITour
from wt.tourism.interfaces import ITourismSettings
from zope.component import getUtility

import re


NBSP = "\u00a0"


def settings():
    """The Tourism settings as a dict, with "" for anything not set."""
    registry = getUtility(IRegistry)
    proxy = registry.forInterface(ITourismSettings, prefix="wt.tourism", check=False)
    return {name: getattr(proxy, name, None) or "" for name in ITourismSettings.names()}


def format_amount(amount, currency=""):
    """2200 -> "R2 200", grouping thousands with a no-break space."""
    if amount is None:
        return ""
    return f"{currency}{amount:,}".replace(",", NBSP)


class TourMixin:
    @property
    def settings(self):
        if not hasattr(self, "_settings"):
            self._settings = settings()
        return self._settings

    def price(self, amount):
        return format_amount(amount, self.settings.get("currency_symbol") or "")

    def price_suffix(self, note=None):
        return note or self.settings.get("price_suffix") or ""


class TourView(TourMixin, BrowserView):
    """The tour page."""

    def prices(self):
        return [
            {
                "label": p.get("label"),
                "price": self.price(p.get("amount")),
                "suffix": self.price_suffix(p.get("note")),
            }
            for p in (self.context.prices or [])
        ]

    def pickup_note(self):
        return (
            self.context.pickup_note or self.settings.get("default_pickup_note") or ""
        )

    def text(self):
        text = getattr(self.context, "text", None)
        return text.output_relative_to(self.context) if text else ""

    def photos(self):
        """The Images inside the tour, in folder order, with a ready <img> tag."""
        photos = []
        for brain in api.content.find(
            context=self.context,
            depth=1,
            portal_type="Image",
            sort_on="getObjPositionInParent",
        ):
            obj = brain.getObject()
            scales = obj.restrictedTraverse("@@images")
            tag = scales.tag(
                "image",
                scale="preview",
                alt=obj.Description() or obj.Title(),
                css_class="wt-tour-photo",
                loading="lazy",
            )
            if tag:
                photos.append({
                    "url": f"{obj.absolute_url()}/@@images/image/huge",
                    "tag": tag,
                })
        return photos

    def whatsapp_url(self):
        number = re.sub(r"\D", "", self.settings.get("booking_whatsapp") or "")
        if not number:
            return ""
        message = (self.settings.get("booking_message") or "").replace(
            "{tour}", self.context.Title()
        )
        return f"https://wa.me/{number}" + (
            f"?text={quote(message)}" if message else ""
        )

    def enquiry_url(self):
        """The contact form, with this tour chosen."""
        portal_url = api.portal.get().absolute_url()
        return (
            f"{portal_url}/contact-info?form.widgets.tour={self.context.UID()}#enquiry"
        )

    def availability_url(self):
        return self.settings.get("availability_url") or ""

    def booking_lines(self):
        text = self.settings.get("booking_text") or ""
        return [line for line in text.splitlines() if line.strip()]


class TourListingView(TourMixin, BrowserView):
    """Tour cards for the tours in a folder, or in a collection's results."""

    def tours(self):
        if ICollection.providedBy(self.context):
            brains = self.context.results(batch=False)
        else:
            brains = api.content.find(
                context=self.context, depth=1, sort_on="getObjPositionInParent"
            )
        tours = []
        for brain in brains:
            obj = brain.getObject()
            if not ITour.providedBy(obj):
                continue
            tours.append({
                "url": obj.absolute_url(),
                "title": obj.Title(),
                "summary": obj.summary or obj.Description(),
                "duration": obj.duration,
                "from_price": self.price(obj.from_price)
                if obj.from_price is not None
                else "",
                "suffix": self.price_suffix(),
                "has_image": bool(getattr(obj, "image", None)),
                "image_caption": getattr(obj, "image_caption", "") or obj.Title(),
                "obj": obj,
            })
        return tours

    def text(self):
        text = getattr(self.context, "text", None)
        return text.output_relative_to(self.context) if text else ""
