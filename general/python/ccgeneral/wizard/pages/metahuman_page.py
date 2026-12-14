""" Create and publish the metahuman """
import os
from CCPySide import QtWidgets, QtCore
from cccore.utils import file_utils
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

    def populate_metahumans(self):
        """
        Populate the metahuman files
        """
        metahuman_dir = self.browse_metahuman_wdg.file_path
        file_names = os.listdir(metahuman_dir)
        valid_file_names = ["head.dna", "body.dna", "ExportManifest.json"]
        all_valid = all(name in valid_file_names for name in file_names)

        def _is_char_dir(p):
            return all(os.path.exists(os.path.join(p, f)) for f in ("head.dna", "body.dna", "ExportManifest.json"))

        candidate_paths = (
            [metahuman_dir] if _is_char_dir(metahuman_dir) else [e.path for e in os.scandir(metahuman_dir) if e.is_dir()]
        )

        # populate the tree widget
        metahuman_files_list = list()
        for mh_path in candidate_paths:
            head_dna = os.path.join(mh_path, "head.dna")
            body_dna = os.path.join(mh_path, "body.dna")
            manifest_path = os.path.join(mh_path, "ExportManifest.json")

            # check the human to publish is valid before adding
            if os.path.exists(head_dna) and os.path.exists(body_dna) and os.path.exists(manifest_path):
                manifest = file_utils.read_file(manifest_path)
                name = manifest["metaHumanName"]
                metahuman_files_list.append(name)

            # add the list of metahumans to the list
            self.tw_metahuman_files.add_item_text_list(metahuman_files_list, checked=False, unchecked=True)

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

        self.data["items_text"] = self.tw_metahuman_files.items_text()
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
        return bool(self.browse_metahuman_wdg.file_path)


