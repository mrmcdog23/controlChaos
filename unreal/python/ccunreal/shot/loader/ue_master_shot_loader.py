""" Import shot to Unreal """
import os
import unreal as ue
import ccunreal.utils.unreal_utils as unreal_utils
import ccunreal.utils.cc_wrap as cc_wrap
import ccunreal.shot.loader.ue_load_shot as ue_load_shot
import ccgeneral.shot.master_loader.master_shot_loader as master_shot_loader
import ccunreal.shot.loader.wdg_import_shot as wdg_import_shot
import ccunreal.unreal_constants as unreal_constants
import cccore.utils.file_utils as file_utils
from CCPySide import QtWidgets, QtCore


class UEMasterShotLoader(master_shot_loader.BaseMasterShotLoader):
    def __init__(self, parent):
        super().__init__(parent=parent)

    def create_layout(self):
        super().create_layout()
        self.wdg_ue_import_shot = wdg_import_shot.UEMasterWidgetImportShot(self)
        self.lyt_additional_wdg.addWidget(self.wdg_ue_import_shot)

    def enable_btn(self):
        """
        Enable the new shot button
        """
        if self.rbn_new_shot.isChecked():
            new_name = self.le_new_shot.text()
            self.btn_import_files.setEnabled(bool(new_name))
        else:
            self.btn_import_files.setEnabled(True)

    @property
    def sequence_name(self):
        return self.cmb_sequence.currentText()

    @property
    def shot_name(self):
        return self.cmb_shot.currentText()

    @property
    def ls_dir(self):
        # type: () -> str
        """ Get the level sequence path """
        ls_dir = ue.Paths.combine([
            unreal_constants.CC_SEQUENCE_DIR,
            self.sequence_name,
            self.shot_name,
        ])
        return ls_dir

    @property
    def ls_path(self):
        ls_name = f"{self.sequence_name}_{self.shot_name}_01"
        return ue.Paths.combine([self.ls_dir, ls_name])

    @property
    def anim_dir(self):
        return ue.Paths.combine([self.ls_dir, "Anim"])

    def import_files(self):
        """
        Import cameras into unreal
        """
        for task_item in self.task_items:
            if task_item.checkState(0) == QtCore.Qt.Unchecked:
                continue

            component_path = self.av_to_metadata.get(task_item.asset_version_id)
            if not component_path:
                continue

            data = file_utils.read_file(component_path)
            additional_data = {
                "sequence_name": self.sequence_name,
                "shot_name": self.shot_name,
                "level_path": self.wdg_ue_import_shot.level_path,
                "ls_path": self.ls_path,
                "anim_dir": self.anim_dir,
                "start_frame": self.start_frame,
                "end_frame": self.end_frame,
                "fps": self.ftshot.fps,
                "import_only": self.rbn_import.isChecked()
            }
            data.update(additional_data)

            ue_load_shot.UELoadShot([task_item.component_path], data)
    cc_wrap.notification("Shot successfully built", "shot_built")


def main():
    """
    Launch the unreal shot loader
    """
    unreal_utils.launch_unreal_win(UEMasterShotLoader)
