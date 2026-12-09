"""One contact form for the site: Plone's contact form, with the questions a tour
operator needs (tour, date, people, pickup).

It replaces /contact-info and is also the display "Contact page with form" for a
page, which then shows its own text (e.g. phone and WhatsApp links) above the form.
When Tourism settings name such a page, /contact-info redirects to it.
"""

from email.message import EmailMessage
from email.utils import formataddr
from plone import api
from plone.app.textfield.value import RichTextValue
from plone.base.interfaces.controlpanel import IMailSchema
from plone.registry.interfaces import IRegistry
from Products.CMFPlone.browser.contact_info import ContactForm
from Products.CMFPlone.browser.interfaces import IContactForm
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from Products.statusmessages.interfaces import IStatusMessage
from smtplib import SMTPException
from wt.tourism import _
from wt.tourism.browser.views import settings
from z3c.form import button
from zope import schema
from zope.component import getUtility
from zope.interface import provider
from zope.schema.interfaces import IContextSourceBinder
from zope.schema.vocabulary import SimpleTerm
from zope.schema.vocabulary import SimpleVocabulary

import logging


log = logging.getLogger(__name__)


@provider(IContextSourceBinder)
def tours_source(context):
    """The site's tours, by UID, in their folder order."""
    brains = api.content.find(portal_type="Tour", sort_on="getObjPositionInParent")
    return SimpleVocabulary([
        SimpleTerm(value=b.UID, token=b.UID, title=b.Title) for b in brains
    ])


class ITourEnquiry(IContactForm):
    """Plone's contact form (name, e-mail, subject, message) and tour questions."""

    sender_phone = schema.TextLine(
        title=_("Phone or WhatsApp"),
        required=False,
    )
    tour = schema.Choice(
        title=_("Tour"),
        source=tours_source,
        required=False,
    )
    tour_date = schema.Date(
        title=_("Preferred date"),
        required=False,
    )
    adults = schema.Int(title=_("Adults"), min=0, max=99, required=False)
    children = schema.Int(title=_("Children"), min=0, max=99, required=False)
    pickup = schema.TextLine(
        title=_("Pickup address"),
        description=_("Where to collect you, e.g. your hotel."),
        required=False,
    )
    # A trap for spam robots: hidden from people, so only robots fill it in.
    website = schema.TextLine(title=_("Leave this empty"), required=False)


# Order on the form: who you are, the tour, then subject and message.
FIELD_ORDER = [
    "sender_fullname",
    "sender_from_address",
    "sender_phone",
    "tour",
    "tour_date",
    "adults",
    "children",
    "pickup",
    "subject",
    "message",
    "website",
]

# The lines of the tour questions in the e-mail.
MAIL_LINES = [
    ("sender_fullname", "Name"),
    ("sender_from_address", "E-mail"),
    ("sender_phone", "Phone or WhatsApp"),
    ("tour", "Tour"),
    ("tour_date", "Preferred date"),
    ("adults", "Adults"),
    ("children", "Children"),
    ("pickup", "Pickup address"),
]


class TourEnquiryForm(ContactForm):
    template = ViewPageTemplateFile("templates/contact.pt")
    schema = ITourEnquiry

    def updateFields(self):
        super().updateFields()
        self.fields = self.fields.select(*FIELD_ORDER)
        self.fields["subject"].field = schema.TextLine(
            __name__="subject",
            title=IContactForm["subject"].title,
            required=False,
        )

    def __call__(self):
        if self.__name__ == "contact-info":
            page = self.contact_page()
            if page is not None:
                query = self.request.get("QUERY_STRING")
                url = page.absolute_url() + (f"?{query}" if query else "")
                self.request.response.redirect(url)
                return ""
        return super().__call__()

    def contact_page(self):
        path = (settings().get("contact_page") or "").strip().strip("/")
        if not path:
            return None
        portal = api.portal.get()
        try:
            return portal.restrictedTraverse(path)
        except Exception:
            return None

    def page_text(self):
        """The text of the page this form shows on; nothing at /contact-info."""
        text = getattr(self.context, "text", None)
        if isinstance(text, RichTextValue):
            return text.output_relative_to(self.context)
        return ""

    def updateWidgets(self):
        super().updateWidgets()
        self.widgets["website"].addClass("wt-hp")
        self.widgets["website"].autocomplete = "off"
        # Plone's forms ignore the request on GET; still take the tour from a
        # tour page's "Send an enquiry" link.
        tour = self.widgets["tour"]
        token = self.request.form.get("form.widgets.tour")
        if (
            self.request.method == "GET"
            and isinstance(token, str)
            and token in [term.token for term in tour.terms]
        ):
            tour.value = (token,)

    def recipients(self):
        configured = settings().get("enquiry_email") or ""
        addresses = [a.strip() for a in configured.split(",") if a.strip()]
        if addresses:
            return addresses
        registry = getUtility(IRegistry)
        site = registry.forInterface(IMailSchema, prefix="plone").email_from_address
        return [site] if site else []

    def mailhost_is_configured(self):
        return super().mailhost_is_configured() and bool(self.recipients())

    @button.buttonAndHandler(_("Send"), name="send")
    def handle_send(self, action):
        if self.request.method != "POST":
            return
        if self.request.form.get("form.widgets.website"):
            # A robot filled in the trap: pretend it worked, send nothing.
            self.success = True
            return
        data, errors = self.extractData()
        if errors:
            IStatusMessage(self.request).add(self.formErrorsMessage, type="error")
            return
        self.success = self.send_message(data)

    def tour_title(self, uid):
        brains = api.content.find(UID=uid) if uid else []
        return brains[0].Title if brains else ""

    def mail_body(self, data):
        lines = []
        for name, label in MAIL_LINES:
            value = data.get(name)
            if name == "tour":
                value = self.tour_title(value)
            if value not in (None, ""):
                lines.append(f"{label}: {value}")
        lines += [
            "",
            data.get("message") or "",
            "",
            "--",
            api.portal.get().absolute_url(),
        ]
        return "\n".join(lines)

    def send_message(self, data):
        """E-mail the enquiry; True if it went."""
        tour = self.tour_title(data.get("tour"))
        subject = data.get("subject") or (
            f"Enquiry: {tour}" if tour else "Enquiry from the website"
        )
        name = data.get("sender_fullname") or ""
        registry = getUtility(IRegistry)
        mail_settings = registry.forInterface(IMailSchema, prefix="plone")
        message = EmailMessage()
        message["Subject"] = f"{subject} ({name})" if name else subject
        message["From"] = formataddr((
            mail_settings.email_from_name or "",
            mail_settings.email_from_address,
        ))
        message["To"] = ", ".join(self.recipients())
        message["Reply-To"] = formataddr((name, data["sender_from_address"]))
        message.set_content(self.mail_body(data))
        try:
            api.portal.get_tool("MailHost").send(message, immediate=True)
        except (SMTPException, OSError, RuntimeError) as e:
            log.error("Could not send the enquiry: %s", e)
            IStatusMessage(self.request).add(
                _(
                    "Sorry, your message could not be sent. Please call or "
                    "WhatsApp us instead."
                ),
                type="error",
            )
            return False
        return True
