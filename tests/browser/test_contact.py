from plone import api
from plone.app.textfield.value import RichTextValue
from Products.CMFPlone.tests.utils import MockMailHost
from Products.MailHost.interfaces import IMailHost
from zope.component import getSiteManager

import pytest


@pytest.fixture
def mailhost(portal):
    """A mail host that keeps what it sends, and a site with an e-mail address."""
    portal._original_MailHost = portal.MailHost
    mailhost = MockMailHost("MailHost")
    portal.MailHost = mailhost
    sm = getSiteManager(context=portal)
    sm.unregisterUtility(provided=IMailHost)
    sm.registerUtility(mailhost, provided=IMailHost)
    api.portal.set_registry_record("plone.email_from_address", "site@example.org")
    api.portal.set_registry_record("plone.email_from_name", "Tours website")
    yield mailhost
    portal.MailHost = portal._original_MailHost
    sm.unregisterUtility(provided=IMailHost)
    sm.registerUtility(portal.MailHost, provided=IMailHost)


@pytest.fixture
def tour(portal):
    with api.env.adopt_roles(["Manager"]):
        return api.content.create(
            container=portal, type="Tour", id="cape-point", title="Cape Point Tour"
        )


@pytest.fixture
def contact_page(portal):
    with api.env.adopt_roles(["Manager"]):
        page = api.content.create(
            container=portal,
            type="Document",
            id="contact",
            title="Contact us",
            text=RichTextValue(
                '<p><a href="https://wa.me/27680000000">WhatsApp Andre</a></p>'
            ),
        )
    page.setLayout("contact_view")
    return page


def post(context, name, request, **fields):
    request.method = "POST"
    request.form.update({f"form.widgets.{k}": v for k, v in fields.items()})
    request.form["form.buttons.send"] = "Send"
    return context.restrictedTraverse(name)()


FILLED = {
    "sender_fullname": "Jane Visitor",
    "sender_from_address": "jane@example.com",
    "sender_phone": "+44 7700 900000",
    "adults": "2",
    "children": "1",
    "pickup": "Victoria & Alfred Hotel",
    "message": "Can you collect us at 8?",
}


class TestContactForm:
    def test_replaces_plones_form(self, portal, mailhost):
        html = portal.restrictedTraverse("@@contact-info")()
        assert "Send us a message" in html
        assert "form.widgets.pickup" in html

    def test_sends_enquiry(self, portal, http_request, mailhost, tour):
        html = post(portal, "@@contact-info", http_request, tour=[tour.UID()], **FILLED)
        assert "Thank you" in html
        assert len(mailhost.messages) == 1
        message = mailhost.messages[0].decode()
        assert "Subject: Enquiry: Cape Point Tour (Jane Visitor)" in message
        assert "To: site@example.org" in message
        assert "Reply-To: Jane Visitor <jane@example.com>" in message
        assert "Tour: Cape Point Tour" in message
        assert "Pickup address: Victoria & Alfred Hotel" in message
        assert "Can you collect us at 8?" in message

    def test_enquiry_email_setting(self, portal, http_request, mailhost):
        api.portal.set_registry_record(
            "wt.tourism.enquiry_email", "andre@example.org, alyson@example.org"
        )
        post(portal, "@@contact-info", http_request, **FILLED)
        message = mailhost.messages[0].decode()
        assert "To: andre@example.org, alyson@example.org" in message
        assert "Subject: Enquiry from the website (Jane Visitor)" in message

    def test_robots_are_ignored(self, portal, http_request, mailhost):
        html = post(
            portal, "@@contact-info", http_request, website="http://spam", **FILLED
        )
        assert "Thank you" in html
        assert mailhost.messages == []

    def test_required_fields(self, portal, http_request, mailhost):
        html = post(portal, "@@contact-info", http_request, sender_fullname="Jane")
        assert "Thank you" not in html
        assert mailhost.messages == []

    def test_no_form_without_mail_settings(self, portal):
        html = portal.restrictedTraverse("@@contact-info")()
        assert "Send us a message" not in html


class TestContactPage:
    def test_page_shows_text_and_form(self, contact_page, mailhost):
        html = contact_page()
        assert "WhatsApp Andre" in html
        assert "Send us a message" in html

    def test_contact_info_redirects_to_page(self, portal, http_request, contact_page):
        api.portal.set_registry_record("wt.tourism.contact_page", "/contact")
        http_request["QUERY_STRING"] = "form.widgets.tour=abc"
        portal.restrictedTraverse("@@contact-info")()
        assert http_request.response.getHeader("location") == (
            f"{contact_page.absolute_url()}?form.widgets.tour=abc"
        )

    def test_tour_preselected(self, portal, http_request, mailhost, tour):
        http_request.form["form.widgets.tour"] = tour.UID()
        html = portal.restrictedTraverse("@@contact-info")()
        assert f'selected="selected" value="{tour.UID()}"' in html
