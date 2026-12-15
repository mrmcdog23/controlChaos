""" Create and publish the metahuman """
import os
import glob
from CCPySide import QtWidgets, QtCore
from ccgeneral.wizard.pages.base_page import BasePublishPage
from ccgeneral.widgets.line_browser import LineBrowser
from ccgeneral.widgets.tree_widget import CCTreeWidget


class MetahumanPage(BasePublishPage):
    title = "Metahuman Page"
    subtitle = "Make a turntable of the asset on publish"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.create_layouts()
        self.connect_signals()

    def create_layouts(self):
        """
        Create the main layout of the page
        """
        self.browse_metahuman_wdg = LineBrowser(
            self, "dir", "Select Directory File", "", "Directory File")
        self.lyt_select_dir.addWidget(self.browse_metahuman_wdg)
        self.tw_metahuman_files = CCTreeWidget(["Metahuman"])
        self.lyt_list_metahuman.addWidget(self.tw_metahuman_files)

    def connect_signals(self):
        """
        Connect the signals to the widgets
        """
        self.browse_metahuman_wdg.line_edit.textChanged.connect(self.populate_metahumans)
        self.tw_metahuman_files.itemChanged.connect(self.complete_change)

    def get_metahuman_folder_names(self):
        # type: () -> set
        """
        From the selected folder get a list of metahuman folders

        Returns:
            metahuman_folders: Metahuman folders to check
        """
        metahuman_folders = set()
        metahuman_files = glob.glob(f"{self.browse_metahuman_wdg.file_path}/*/*.dna")
        for metahuman_file in metahuman_files:
            metahuman_file_dir = os.path.dirname(metahuman_file)
            metahuman_folder_name = os.path.basename(metahuman_file_dir)
            metahuman_folders.add(metahuman_folder_name)
        return metahuman_folders

    def complete_change(self):
        self.completeChanged.emit()

    def populate_metahumans(self):
        """
        Populate the metahuman files
        """
        metahuman_folders = self.get_metahuman_folder_names()
        self.tw_metahuman_files.add_item_text_list(metahuman_folders, checked=False, unchecked=True)
        self.completeChanged.emit()

    def validatePage(self):
        """
        Store the thumbnail path in the wizard data
        """
        import_options = {
            "import_head": self.chk_import_head.isChecked(),
            "import_body": self.chk_import_body.isChecked(),
            "import_textures": self.chk_import_textures.isChecked(),
            "combine_skeletons": self.chk_combine_skeletons.isChecked(),
            "scene_orientation": self.cmb_up_axis.currentText()
        }
        settings = QtCore.QSettings("cc", "settings")

        self.data["export_name"] = self.tw_metahuman_files.items_text()[0]
        self.data["source_folder"] = self.browse_metahuman_wdg.file_path
        self.data["import_options"] = import_options
        self.data["log_prefix"] = "metahuman_publish"
        self.data["advanced_skeleton_dir"] = settings.value("advanced_skeleton_dir")
        return True

    def isComplete(self):
        # type: () -> bool
        """
        Check there is some text in the description

        Returns:
            Whether there is text in the description
        """
        if not self.browse_metahuman_wdg.file_path:
            return False
        if not self.tw_metahuman_files.items_text():
            return False
        return True


