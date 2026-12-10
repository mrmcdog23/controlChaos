""" Wizard for publishing assets """
import maya.cmds as cmds
import ccmaya.utils.maya_utils as maya_utils
import ccmaya.wizard.exporter.metahuman_exporter as metahuman_exporter
from ccgeneral.wizard.pages.complete_page import CompletePage
from ccgeneral.wizard.pages.context_page import MetahumanContextPage
from ccmaya.wizard.pages.maya_progress_page import MayaProgressPage
from ccmaya.wizard.maya_base_wizard import MayaBaseWizard
from ccgeneral.wizard.pages.metahuman_page import MetahumanPage


class MetahumanPublishWizard(MayaBaseWizard):
    title = "Asset Publisher"

    def __init__(self, parent=None):
        super(MetahumanPublishWizard, self).__init__(parent)
        self.exporter = metahuman_exporter.MetahumanExporter()

    @staticmethod
    def entity_type():
        # type: () -> str
        """ The entity type so export to check against """
        return "asset"

    @property
    def wizard_pages(self):
        """
        List of wizard pages to add

        Returns:
            pages (list[QtWidgets.QWizardPage]): List of wizard pages
        """
        pages = [
            MetahumanPage,
            MetahumanContextPage,
            MayaProgressPage,
            CompletePage
        ]
        return pages


def main():
    """
    Launch the asset publish wizard
    """
    maya_utils.launch_wizard(MetahumanPublishWizard)
