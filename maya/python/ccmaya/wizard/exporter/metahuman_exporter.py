import sys
import maya.mel as mel
import mh_character_assembler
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

        # build the selected character directory
        selected_character = {
            "bodyDnaPath": f"{source_folder}/body.dna",
            "mapsDirPath": f"{source_folder}/Maps/",
            "masksDirPath": f"{source_folder}/Masks/",
            "headDnaPath": f"{source_folder}/head.dna",
        }

        self.logger.info(f"Selected character: {selected_character}")
        self.logger.info(f"Import options: {import_options}")
        '''
        # create the metahuman
        char_import_inst = mh_character_assembler.importer.CharacterImporter()
        char_import_inst.execute(selected_character, import_options)

        # delete the unwanted group
        cmds.rename("rig" , "RIG")
        if cmds.objExists("Lights"):
            cmds.delete("Lights")
        '''
        cmds.file("C:/Users/joele/Downloads/meta_human/scene.mb", open=True, force=True)

        advanced_skeleton_path = self.project_data.get_relative_path("maya/mel/AdvancedSkeleton.mel")
        name_matcher_path = self.project_data.get_relative_path("maya/mel/nameMatcher_args_procs.mel")


        #mel.eval('source "C:/Users/joele/Documents/Code/controlChaos/maya/mel/AdvancedSkeleton.mel";')
        #mel.eval('source "C:/Users/joele/Documents/Code/controlChaos/maya/mel/nameMatcher_args_procs.mel";')

        #mel.eval(f'source "{advanced_skeleton_path}";')
        mel.eval(f'source "{name_matcher_path}";')

        mel.eval('source "C:/Users/joele/Documents/maya/scripts/skeleton/AdvancedSkeleton.mel";')
        #mel.eval('source "C:/Users/joele/Downloads/nameMatcher_args_procs.mel";')
        #mel.eval('source "C:/Users/joele/Documents/maya/scripts/skeleton/AdvancedSkeletonFiles/panel/panel.mel";')


        #mel.eval('asMappingUI nameMatcher "";')
        #mel.eval('asNameMatcherCheck;')
        mel.eval('runBuild;')
        mel.eval('asReBuildAdvancedSkeleton;')
        #mel.eval('asMappingUIFunction AutoRigConstraint;')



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