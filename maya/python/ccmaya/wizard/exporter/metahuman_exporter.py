import os
import sys
import maya.cmds as cmds
import maya.mel as mel
import cccore.utils.file_utils as file_utils
import cccore.data.server_data as server_data
from ccmaya.wizard.exporter.asset_exporter import AssetExporter


class MetahumanExporter(AssetExporter):
    def __init__(self):
        super().__init__()
        self.project_data = server_data.ProjectData()

    def open_file(self):
        """ Override the open file as it's not need"""
        pass

    def export(self):
        """
        Run the export  and assembly of the metahuman
        """
        self.data["task_name"] = "rigging"

        import_options = self.data["import_options"]
        source_folder = self.data["source_folder"]
        export_name = self.data["export_name"]
        skeleton_dir = file_utils.join_file_names(source_folder, export_name)

        # build the selected character directory
        selected_character = {
            "bodyDnaPath": f"{skeleton_dir}/body.dna",
            "mapsDirPath": f"{skeleton_dir}/Maps/",
            "masksDirPath": f"{skeleton_dir}/Masks/",
            "headDnaPath": f"{skeleton_dir}/head.dna",
        }

        self.logger.info(f"Selected character: {selected_character}")
        self.logger.info(f"Import options: {import_options}")

        # create the metahuman
        import mh_character_assembler
        char_import_inst = mh_character_assembler.importer.CharacterImporter()
        char_import_inst.execute(selected_character, import_options)

        # delete the unwanted group
        if cmds.objExists("Lights"):
            cmds.delete("Lights")

        cc_advanced_skeleton = file_utils.join_file_names(
            self.data["advanced_skeleton_dir"], "cc_advanced_skeleton.mel")
        self.logger.info(f"CC Advanced skeleton: {cc_advanced_skeleton}")
        mel.eval(f'source "{cc_advanced_skeleton}";')

        name_matcher_path = self.project_data.get_relative_path("maya/mel/name_matcher.mel")
        constrain_joints = self.project_data.get_relative_path("maya/mel/constrain_joints.mel")
        joint_mappings = self.project_data.get_relative_path("maya/mel/joint_mappings.mel")

        mel.eval(f'source "{name_matcher_path}";')
        mel.eval(f'source "{constrain_joints}";')
        mel.eval(f'source "{joint_mappings}";')

        mel.eval('run_name_matcher;')
        mel.eval('asBuildAdvancedSkeleton;')
        mel.eval('constrain_joints_mappings;')

        if cmds.objExists("asFitModeManualUpdateFromBuild"):
            cmds.delete("asFitModeManualUpdateFromBuild")
        cmds.rename("Group", "ctrl_group")
        cmds.parent("ctrl_group", "rig")

        # save a temp version of the file to publish
        temp_maya_file = file_utils.temp_file_path("metahuman_publish", extension=".ma")
        cmds.file(rename=temp_maya_file)
        cmds.file(save=True, type="mayaAscii")

        # store file path in the data
        self.logger.info(f"Meta Human exported {temp_maya_file}")
        self.data["wip_file_path"] = temp_maya_file

        # run main asset export
        super().export()


if __name__ == "__main__":
    exporter = MetahumanExporter()
    exporter.batch_process(sys.argv[1])