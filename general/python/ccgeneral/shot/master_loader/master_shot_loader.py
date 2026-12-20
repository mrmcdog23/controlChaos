""" Import shot to Unreal """
import os
import cccore.base_ui as base_ui
import cccore.utils.file_utils as file_utils
import cccore.utils.cc_logging as cc_logging
import ccftrack.shot as shot
import ccftrack.asset as asset
import ccftrack.asset_version as ft_version
import ccftrack.query as query
import ccgeneral.shot.master_loader.shot_item as shot_item
from CCPySide import QtWidgets, QtCore, QtGui
from ccgeneral.widgets.tree_widget import CCTreeWidget


class BaseMasterShotLoader(base_ui.WidgetBase):
    title = "Import Shot"
    window_icon = "shot"
    control_chaos_ss = "../../css/ue_stylesheet.css"
    SUPPORTED_EXT = [".fbx"]

    def __init__(self, parent):
        super().__init__(parent=parent)
        self.ui_settings = QtCore.QSettings('controlChaos', 'ue_load_shot')
        self.ftshot = shot.FtShot()
        self.ftasset = asset.FtAsset(session=self.ftshot.session)
        self.ftver = ft_version.FtAssetVersion(session=self.ftshot.session)
        self.ftquery = query.FtQuery(session=self.ftshot.session)
        self.logger = cc_logging.cc_logger()
        self.ctx = None

        self.data = dict()
        self.av_to_metadata = dict()
        self.component_item = dict()
        self.task_items = list()

        self.create_layout()
        self.populate_sequences()
        self.populate_shots()
        self.update_shot_data()
        self.connect_signals()
        self.setMinimumWidth(500)
        self.resize(500, 600)

    @property
    def start_frame(self):
        # type: () -> int
        """ The start frame in the ui """
        return self.sb_start_frame.value()

    @property
    def end_frame(self):
        # type: () -> int
        """ The end frame in the ui """
        return self.sb_end_frame.value()

    def create_layout(self):
        """
        Create the layout for the ui
        """
        self.tw_components = CCTreeWidget(["Asset Name", "Task Name", "Version"])
        self.tw_components.set_column_widths([250, 100])
        self.lyt_components_tree.addWidget(self.tw_components)

    def connect_signals(self):
        """
        Connect the signals to the widgets
        """
        self.cmb_sequence.currentIndexChanged.connect(self.populate_shots)
        self.cmb_shot.currentIndexChanged.connect(self.update_shot_data)
        self.btn_import_files.clicked.connect(self.import_files)

    def populate_sequences(self):
        """
        Populate the sequences from FTrack
        """
        self.cmb_sequence.addItems(self.ftshot.sequence_names)

    def populate_shots(self):
        """
        Populate the shots on FTrack
        """
        self.ftshot.sequence_name = self.cmb_sequence.currentText()
        self.cmb_shot.blockSignals(True)
        self.cmb_shot.clear()
        self.cmb_shot.addItems(self.ftshot.shot_names)
        self.cmb_shot.blockSignals(False)
        self.update_shot_data()

    def update_shot_data(self):
        """
        When the shot is changed populate the list
        """
        self.populate_components()
        self.set_frame_range()

    def populate_components(self):
        """
        Update the version list based on the asset selection
        """
        # reset the tree and the dictionaries
        self.tw_components.clear()
        self.component_item = dict()
        self.task_items = list()
        self.av_to_metadata = dict()
        added_paths = list()

        # gather the shot data
        sequence_name = self.cmb_sequence.currentText()
        shot_name = self.cmb_shot.currentText()
        shot_id = self.ftshot.get_shot_id(sequence_name, shot_name)
        components = self.ftquery.get_shot_component_data(shot_id)

        # loop through all the shot components
        for component in components:
            ftdata = shot_item.FTrackData(component)
            component_path = file_utils.get_component_path(component)

            # if it is the metadata add it to the dictionary
            is_metadata = component["name"] == "metadata"
            if is_metadata and os.path.exists(component_path) and component_path.endswith(".json"):
                self.av_to_metadata[ftdata.asset_version_id] = component_path
                continue

            # check if it is a supported component
            ext_tuple = tuple(self.SUPPORTED_EXT)
            if not component_path.endswith(ext_tuple):
                continue

            # remove any duplicates
            if component_path in added_paths:
                continue
            added_paths.append(component_path)

            # Check if the item to use already exists
            ftdata = shot_item.FTrackData(component)
            if ftdata.item_key in self.component_item:
                version_item = self.component_item[ftdata.item_key]
            else:
                # create the item and add to the tree
                version_item = shot_item.VersionItem(ftdata.component_name, ftdata.task_name)
                self.tw_components.addTopLevelItem(version_item)
                self.tw_components.setItemWidget(version_item, 2, version_item.cmb_versions)
                self.component_item[ftdata.item_key] = version_item

            # update the items data
            version_item.update_data(ftdata)

        # populate the combo box with the version
        for version_item in self.component_item.values():
            version_item.cmb_versions.addItems(version_item.version_numbers)

    def set_frame_range(self):
        """
        Set the frame range from FTrack
        """
        self.ftshot.shot_name = self.cmb_shot.currentText()
        self.sb_start_frame.setValue(self.ftshot.start)
        self.sb_end_frame.setValue(self.ftshot.end)

    def import_files(self):
        pass


def main():
    """
    Launch the maya multi playblast
    """
    import ccmaya.utils.maya_utils as maya_utils
    maya_utils.launch_maya_win(BaseMasterShotLoader)
