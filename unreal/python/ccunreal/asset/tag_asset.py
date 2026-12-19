"""Tag the unreal unpublished asset path """
import os
import unreal as ue
import cccore.base_ui as base_ui
import ccftrack.asset as asset
import ccunreal.utils.unreal_utils as unreal_utils
import ccgeneral.widgets.asset_cmb as asset_cmb
from CCPySide import QtWidgets, QtCore


class TagAsset(base_ui.WidgetBase):
    title = "Tag Unreal Asset"
    window_icon = "asset"
    control_chaos_ss = "../../css/ue_stylesheet.css"

    def __init__(self, parent):
        super().__init__(parent=parent)
        self.ftasset = asset.FtAsset()
        self.create_layout()
        self.connect_signals()

    def create_layout(self):
        """
        Set the interface layout and look
        """
        self.main_layout = QtWidgets.QVBoxLayout()

        # add the asset combo boxes
        self.asset_combo = asset_cmb.AssetCmb(
            ftasset=self.ftasset, hide_tasks=True, hide_ver=True)
        self.btn_tag_asset = QtWidgets.QPushButton("Tag Asset")

        # add the widgets to the ui
        self.main_layout.addWidget(self.asset_combo)
        self.main_layout.addWidget(self.btn_tag_asset)
        self.setLayout(self.main_layout)

    def connect_signals(self):
        """
        Connect signals to widgets
        """
        self.btn_tag_asset.clicked.connect(self.tag)

    def tag(self):
        """
        Tag the path on ftrack with its path
        """
        selected = ue.EditorUtilityLibrary.get_selected_assets()
        self.ftasset.asset_build_type_name = self.asset_combo.asset_build_type
        self.ftasset.asset_build_name = self.asset_combo.asset_build_name
        self.ftasset.ue_unpublished_path = selected[0].get_path_name()
        self.close()


def main():
    """
    Launch the unreal asset tagger
    """
    selected = ue.EditorUtilityLibrary.get_selected_assets()
    if not selected:
        ue.EditorDialog.show_message("No Selection", "No selected assets", ue.AppMsgType.OK)
        return
    unreal_utils.launch_unreal_win(TagAsset)
