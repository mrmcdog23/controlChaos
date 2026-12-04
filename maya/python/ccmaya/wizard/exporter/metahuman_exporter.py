import sys
import mh_character_assembler
import cccore.utils.file_utils as file_utils
from ccmaya.wizard.exporter.asset_exporter import AssetExporter


class MetahumanExporter(AssetExporter):
    def __init__(self):
        super().__init__()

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

        # create the metahuman
        char_import_inst = mh_character_assembler.importer.CharacterImporter()
        char_import_inst.execute(selected_character, import_options)

        # delete the unwanted group
        cmds.rename("rig" , "RIG")
        if cmds.objExists("Lights"):
            cmds.delete("Lights")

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