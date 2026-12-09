"""Module where all interfaces, events and exceptions live."""

from wt.tourism import _
from zope import schema
from zope.interface import Interface
from zope.publisher.interfaces.browser import IDefaultBrowserLayer


class IBrowserLayer(IDefaultBrowserLayer):
    """Marker interface that defines a browser layer."""


class ITourismSettings(Interface):
    """Site-wide settings for tours, edited in Site Setup → Tourism settings."""

    currency_symbol = schema.TextLine(
        title=_("Currency symbol"),
        description=_("Shown before prices, e.g. R, € or $."),
        required=False,
        default="",
    )
    price_suffix = schema.TextLine(
        title=_("Price suffix"),
        description=_("Shown after a price that has no note of its own, e.g. pp."),
        required=False,
        default="pp",
    )
    default_pickup_note = schema.TextLine(
        title=_("Default pickup note"),
        description=_("Shown on tours that have no pickup note of their own."),
        required=False,
        default="",
    )
    booking_whatsapp = schema.TextLine(
        title=_("WhatsApp number for bookings"),
        description=_(
            "International format, e.g. +27 68 956 5342. Empty hides the button."
        ),
        required=False,
        default="",
    )
    booking_message = schema.TextLine(
        title=_("WhatsApp message"),
        description=_("Pre-filled message. {tour} is replaced by the tour's title."),
        required=False,
        default="Hi, I'd like to book the {tour}.",
    )
    booking_text = schema.Text(
        title=_("Booking text"),
        description=_(
            "Shown in the booking box under each tour, e.g. phone numbers. Plain text."
        ),
        required=False,
        default="",
    )
    availability_url = schema.TextLine(
        title=_("Availability page"),
        description=_("Target of the Check availability button, e.g. /availability."),
        required=False,
        default="",
    )
    contact_page = schema.TextLine(
        title=_("Contact page"),
        description=_(
            "Path of the page that shows the contact form, e.g. /contact. Give that "
            'page the display "Contact page with form". Plone\'s contact form '
            "(/contact-info) then sends visitors there. Empty: the form stays at "
            "/contact-info."
        ),
        required=False,
        default="",
    )
    enquiry_email = schema.TextLine(
        title=_("Send enquiries to"),
        description=_(
            "E-mail address(es) the contact form sends to, separated by commas. "
            "Empty: the site's e-mail address (Site Setup → Mail)."
        ),
        required=False,
        default="",
    )
