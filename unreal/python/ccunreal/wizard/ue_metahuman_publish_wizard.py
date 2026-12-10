""" Wizard for publishing assets """
import unreal as ue
import ccgeneral.wizard.base_wizard as base_wizard
import ccunreal.utils.unreal_utils as unreal_utils
from ccgeneral.wizard.pages.context_page import MetahumanContextPage
from ccgeneral.wizard.pages.metahuman_page import MetahumanPage
from ccunreal.wizard.pages.ue_metahuman_progress_page import UEMetahumanProgressPage
#from ccunreal.wizard.pages.metahuman_complete_page import MetahumanCompletePage
from ccgeneral.wizard.pages.complete_page import CompletePage


class UEMetahumanPublishWizard(base_wizard.BaseWizard):
    title = "Unreal Metahuman Publisher"

    def __init__(self, parent=None):
        super(UEMetahumanPublishWizard, self).__init__(parent)
        self.selected = ue.EditorUtilityLibrary.get_selected_assets()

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
            UEMetahumanProgressPage,
            CompletePage
        ]
        return pages


def main():
    """
    Launch the shot publish wizard
    """
    unreal_utils.launch_unreal_win(UEMetahumanPublishWizard)
