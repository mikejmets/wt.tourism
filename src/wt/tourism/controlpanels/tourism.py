from plone.app.registry.browser.controlpanel import ControlPanelFormWrapper
from plone.app.registry.browser.controlpanel import RegistryEditForm
from wt.tourism import _
from wt.tourism.interfaces import ITourismSettings


class TourismSettingsForm(RegistryEditForm):
    schema = ITourismSettings
    schema_prefix = "wt.tourism"
    label = _("Tourism settings")
    description = _("Prices, pickup and booking details shown on every tour.")


class TourismSettingsView(ControlPanelFormWrapper):
    form = TourismSettingsForm
