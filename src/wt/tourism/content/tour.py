"""The Tour content type: a bookable tour or excursion.

A Tour is a container, so its photos (Images) live inside it and show as the gallery.
"""

from collective.z3cform.datagridfield.datagridfield import DataGridFieldFactory
from collective.z3cform.datagridfield.row import DictRow
from plone.autoform import directives
from plone.dexterity.content import Container
from plone.supermodel import model
from wt.tourism import _
from z3c.form.browser.textlines import TextLinesFieldWidget
from zope import schema
from zope.interface import implementer
from zope.interface import Interface


class IPrice(Interface):
    """One price option, e.g. "Full day, from 2200 per person"."""

    label = schema.TextLine(
        title=_("Option"),
        description=_("For example Full day or Half day."),
        required=True,
    )
    amount = schema.Int(
        title=_("From"),
        description=_("The lowest price for this option, in whole currency units."),
        required=True,
        min=0,
    )
    note = schema.TextLine(
        title=_("Note"),
        description=_(
            "Shown after the price. Leave empty for the site's default, e.g. pp."
        ),
        required=False,
    )


class IQuestion(Interface):
    """A frequently asked question about the tour."""

    question = schema.TextLine(title=_("Question"), required=True)
    answer = schema.Text(title=_("Answer"), required=True)


class ITour(model.Schema):
    """Schema of the Tour content type."""

    summary = schema.Text(
        title=_("Introduction"),
        description=_(
            "One or two sentences, shown on tour listings and at the top of the tour."
        ),
        required=False,
    )
    duration = schema.TextLine(
        title=_("Duration"),
        description=_("For example Full day, 8 to 9 hours."),
        required=False,
    )
    start_time = schema.TextLine(
        title=_("Start"),
        description=_("For example 8:30 am (flexible)."),
        required=False,
    )

    directives.widget("prices", DataGridFieldFactory)
    prices = schema.List(
        title=_("Prices"),
        description=_("One row per option. Listings show the lowest price."),
        value_type=DictRow(title=_("Price"), schema=IPrice),
        required=False,
        default=[],
        missing_value=[],
    )
    price_note = schema.TextLine(
        title=_("Price note"),
        description=_("For example: entrance fees are not included."),
        required=False,
    )
    pickup_note = schema.TextLine(
        title=_("Pickup"),
        description=_(
            "Leave empty to use the default pickup note from Tourism settings."
        ),
        required=False,
    )

    directives.widget("highlights", TextLinesFieldWidget, klass="form-control", rows=6)
    highlights = schema.List(
        title=_("Highlights"),
        description=_("One per line."),
        value_type=schema.TextLine(),
        required=False,
        default=[],
        missing_value=[],
    )

    model.fieldset("questions", label=_("Questions"), fields=["faqs"])
    directives.widget("faqs", DataGridFieldFactory)
    faqs = schema.List(
        title=_("Questions and answers"),
        value_type=DictRow(title=_("Question"), schema=IQuestion),
        required=False,
        default=[],
        missing_value=[],
    )


@implementer(ITour)
class Tour(Container):
    """A tour."""

    @property
    def from_price(self):
        """The lowest price of all options, or None when there are none."""
        amounts = [
            p["amount"] for p in (self.prices or []) if p.get("amount") is not None
        ]
        return min(amounts) if amounts else None
