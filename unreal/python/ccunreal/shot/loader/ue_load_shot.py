""" Load the unreal shot """
import os
import unreal as ue
import ccunreal.utils.sequencer_utils as sequencer_utils
import ccunreal.utils.unreal_utils as unreal_utils
import ccunreal.utils.api_wrap as api_wrap
import ccunreal.unreal_constants as unreal_constants
import ccunreal.shot.cache_importer as cache_importer
import ccunreal.asset.fbx_asset_import as fbx_asset_import
import ccftrack.asset_version as asset_version


# constants
MATERIAL = unreal_constants.MATERIAL
LS_PREFIX = unreal_constants.LS_PREFIX
MP_PREFIX = unreal_constants.MP_PREFIX


class UELoadShot(object):
    """
    Load the shot into unreal from its selected asset version
    """
    def __init__(self, import_file_list, data):
        # type: (list[str], str, str, str, int, int) -> None
        """
        Args:
            import_file_list: List of files to import
            shot_name: Name of the shot importing
            level_path: Path of the map to load
            start_frame: First frame of the sequence
            end_frame: Last frame of the sequence
        """
        self.import_file_list = import_file_list
        self.data = data

        self.level_path = data["level_path"]
        self.ls_path = data["ls_path"]
        self.anim_dir = data["anim_dir"]
        self.start_frame = data["start_frame"]
        self.end_frame = data["end_frame"]
        self.fps = data["fps"]
        self.import_only = data["import_only"]

        self.cam_data = dict()
        self.ls = None
        self.imported_obj_paths = list()
        self.imported_anim_sequences = list()
        self.asset_registry = ue.AssetRegistryHelpers.get_asset_registry()
        self.ftver = asset_version.FtAssetVersion()
        self.run_import()

    def run_import(self):
        """
        Import the shot into Unreal
        """
        self.create_level()
        self.create_ls()
        self.create_master_ls()
        self.open_sequence()
        self.animation_import()
        self.save_level_and_ls()
        self.set_camera_settings()

    def create_level(self):
        """
        Create or load the map to use
        """
        # Create a new empty level
        if ue.EditorAssetLibrary.does_asset_exist(self.level_path):
            ue.EditorLevelLibrary.load_level(self.level_path)
        else:
            ue.EditorLevelLibrary.new_level(self.level_path)
            unreal_utils.create_sky_and_lights()

        # save the map and level sequence
        subsys = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
        subsys.save_asset(self.level_path)
        ue.log(f"Level path: {self.level_path}")

    def create_ls(self):
        """
        Create the shot level and level sequence
        """
        # create the level sequence first
        if ue.EditorAssetLibrary.does_asset_exist(self.ls_path):
            self.ls = ue.load_asset(self.ls_path)
        else:
            self.ls = sequencer_utils.create_level_sequence(self.ls_path, self.fps)
            subsys = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
            subsys.save_asset(self.ls.get_full_name())
            ue.log(f"Level sequence path: {self.ls.get_full_name()}")

        # set the sequence frame range
        sequencer_utils.set_level_sequence_view_range(
            self.ls, self.start_frame, self.end_frame, self.fps
        )

        # add metadata to the level sequence
        metadata_dict = dict()
        # TODO: add task name
        for key in ["sequence_name", "shot_name"]:
            metadata_dict[key] = self.data[key]
        unreal_utils.apply_metadata(metadata_dict, self.ls)

    def create_master_ls(self):
        """
        Create a master level sequence
        """
        sequence_name = self.data["sequence_name"]
        ls_master_path = f"{unreal_constants.CC_SEQUENCE_DIR}/{sequence_name}/Master_{sequence_name}_01"
        ue.log_warning(f"ls_master_path: {ls_master_path}")

        if not ue.EditorAssetLibrary.does_asset_exist(ls_master_path):
            sequencer_utils.create_level_sequence(ls_master_path, self.fps)
            subsys = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
            subsys.save_asset(ls_master_path)

    def open_sequence(self):
        """
        Open the level sequence at the end of the import
        """
        if not self.import_only:
            ue.LevelSequenceEditorBlueprintLibrary.open_level_sequence(self.ls)

    def animation_import(self):
        """
        Check for the scene assets and load them if their missing
        """
        for fbx_path in self.import_file_list:
            file_data = self.data["exported_files_to_data"][fbx_path]

            if file_data["is_camera"]:
                self.import_camera_animation(fbx_path, file_data)
                self.cam_data = file_data

            elif file_data["is_skeleton_mesh"]:
                # get the maya animation directory
                namespace = file_data["namespace"]
                anim_folders = [self.anim_dir, namespace, f"maya_{namespace}"]
                maya_anim_dir = ue.Paths.combine(anim_folders)

                # import the maya animation
                self.import_skeleton_mesh_animation(
                    fbx_path,
                    maya_anim_dir,
                    file_data
                )

                # check if there is an unreal assets path
                if self.ftver.ue_unpublished_path:
                    skeleton = ue.load_asset(self.ftver.ue_unpublished_path)
                    ue_anim_dir = ue.Paths.combine([self.anim_dir, namespace])

                    # import the animation into the directory of the unreal asset
                    self.import_skeleton_mesh_animation(
                        fbx_path,
                        ue_anim_dir,
                        file_data,
                        skeleton=skeleton
                    )
            else:
                self.import_static_mesh(file_data)

    def import_skeleton_asset(self, file_data):
        # type: (dict) -> (ue.Skeleton, ue.SkeletonMesh)
        """
        Import the skeleton asset from the file data

        Args:
            file_data: THe information of the asset

        Returns:
            skeleton: The unreal skeleton asset
            skeleton_mesh: The unreal skeleton mesh as an asset
        """
        # import the actor and its fbx path
        self.ftver.asset_version_id = file_data["ftrack_id"]
        asset_importer = fbx_asset_import.FBXAssetImport(
            file_data["asset_fbx_path"], self.ftver, True)
        asset_importer.import_asset()
        return asset_importer.skeleton, asset_importer.skeleton_mesh

    def import_skeleton_mesh_animation(self, fbx_path, anim_dir, file_data, skeleton=None):
        # type: (str, str, dict, Optional[ue.Skeleton]) -> None
        """
        Import the actor with the animation

        Args:
            fbx_path: Path of the fbx file to import
            anim_dir: Directory to save the animation to
            file_data: Data of the animation to import
            skeleton: The skeleton to use to load the animation on to
        """
        ue.log_warning(f"Importing animation path: {file_data}")

        # import the actor and its fbx path
        if not skeleton:
            skeleton, skeleton_mesh = self.import_skeleton_asset(file_data)
            if not skeleton:
                raise Exception(f"No skeleton found for {file_data}")

        # import animation on to the unreal rig
        ue.log_warning(f"Importing animation path: {fbx_path}")
        anim_importer = cache_importer.CacheImporter(anim_dir, fbx_path)
        try:
            anim_importer.import_animation(skeleton=skeleton)
        except RuntimeError:
            pass
        
        # get the object path to its type and remove the other asset types
        ue.log_warning(f"Searching for sequence: {anim_dir}")
        anim_sequences = unreal_utils.get_objects_of_type_from_dir(
            anim_dir, unreal_constants.ANIM_SEQUENCE)
        ue.log_warning(f"Found sequences: {anim_sequences}")

        # get the actor name and version
        actor_name = file_data["namespace"]
        if "maya_" in anim_dir:
            actor_name = f"maya_{actor_name}"
        version_num = self.data["version_num"]

        # get the import animation sequence path
        new_name_clip_path = None
        for anim_sequence in anim_sequences:
            if anim_sequence in self.imported_anim_sequences:
                ue.log_warning(f"Already imported: {anim_sequence}")
                continue

            if actor_name in anim_sequence:
                # rename the clip to make it clean
                clip_name = f"{actor_name}_v{str(version_num).zfill(3)}"
                new_name_clip_path = ue.Paths.combine([anim_dir, clip_name])
                ue.log_warning(f"Renamed: {anim_sequence} -> {new_name_clip_path}")

                # rename clip
                ue.EditorAssetLibrary.rename_asset(anim_sequence, new_name_clip_path)
                new_name_clip = ue.load_asset(new_name_clip_path)
                self.imported_anim_sequences.append(new_name_clip.get_path_name())
                break

        if not new_name_clip_path:
            raise Exception(f"No animation found for {fbx_path}")

        ue.log(f"Animation sequence path: {new_name_clip_path}")

        # add the actor to the level
        ue.log_warning(self.ftver.asset_build_name)
        self.spawn_actor_to_level(skeleton, new_name_clip_path, actor_name)

    def spawn_actor_to_level(self, skeleton, anim_sequence_path, asset_key):
        # type: (ue.Object, str, str) -> None
        """
        Add the actor to the level along with the animation

        Args:
            skeleton: The skeleton asset to add
            anim_sequence_path: Path of the new animation sequence
            asset_key: Name of the actor component
        """
        if self.import_only:
            ue.log_warning("Import only not building level sequence")
            return

        ue.log_warning(f"Loading {anim_sequence_path} on {asset_key}")
        actor = self.find_actor_with_label(asset_key)
        if not actor:
            ue.log_warning(f"Actor {asset_key} not found. Spawning {skeleton}")
            actor = api_wrap.spawn_actor_from_object(skeleton)
            actor.set_actor_label(asset_key)

        actor_binding = self.ls.find_binding_by_name(asset_key)
        if ue.MovieSceneBindingExtensions.is_valid(actor_binding):
            ue.log_warning(f"Actor binding {asset_key} found. Removing...")
            for track in actor_binding.find_tracks_by_type(ue.MovieSceneSkeletalAnimationTrack):
                actor_binding.remove_track(track)
                # clear the previous bindings
        else:
            # add the actor and create the track and the section
            actor_binding = self.ls.add_possessable(actor)
            ue.log_warning(f"Created actor binding {actor}")

        self.add_binding_version_tag(actor_binding)
        anim_track = actor_binding.add_track(ue.MovieSceneSkeletalAnimationTrack)
        anim_section = anim_track.add_section()

        # Get level sequence start and end frame
        # Set section range to level sequence start and end frame
        anim_section.set_range(self.start_frame, self.end_frame)

        # Get the section, get the parameters, set animation to anim sequence asset
        anim_seq = ue.load_asset(anim_sequence_path)
        anim_section.params.animation = anim_seq

    @staticmethod
    def find_actor_with_label(actor_label):
        # type: (str) -> Optional[ue.Actor]
        """
        Find an actor with a label on the level

        Args:
            actor_label: Actor label to find

        Returns:
            actor: The actor found matching the label
        """
        level_actors = ue.EditorLevelLibrary.get_all_level_actors()
        for actor in level_actors:
            if actor.get_actor_label() == actor_label:
                return actor

    def add_float_track(self, binding, prop_name, prop_path, value):
        # type: (ue.MovieSceneBindingProxy, str, str, float) -> None
        """
        Add a float track to the camera binding and set the value

        Args:
            binding: the camera component binding
            prop_name: Name of the property to set
            prop_path: Path of the property to set
            value: The value to set on the property
        """
        track = binding.add_track(ue.MovieSceneFloatTrack)
        track.set_property_name_and_path(prop_name, prop_path)
        section = track.add_section()
        section.set_range(self.ls.get_playback_start(), self.ls.get_playback_end())
        channel = section.get_all_channels()[0]
        channel.set_default(value)    # constant value for the whole section

    def import_camera_animation(self, fbx_path, file_data):
        # type: (str) -> None
        """
        Import a camera into the level sequence by
        creating then importing the fbx afterwards

        Args:
            fbx_path: Path of the camera fbx file
        """
        if self.import_only:
            ue.log_warning("Import only so not loading any camera")
            return

        camera_name = file_data["namespace"]
        editor_subsys = ue.get_editor_subsystem(ue.LevelSequenceEditorSubsystem)

        # check for existing camera first
        binding = self.ls.find_binding_by_name(camera_name)
        if ue.MovieSceneBindingExtensions.is_valid(binding):
            ue.log_warning(f"Found camera binding {camera_name} -> {binding}")
        else:
            # if no binding found spawn one
            ue.log_warning("Creating camera...")
            binding, camera_actor = editor_subsys.create_camera(spawnable=False)
            camera_actor.set_actor_label(camera_name)

        # apply the sequence animation
        world = ue.EditorLevelLibrary.get_editor_world()
        ue.SequencerTools.import_level_sequence_fbx(
            world, self.ls, [binding], unreal_utils.camera_ue_options(), fbx_path
        )
        self.add_binding_version_tag(binding)

        comp_binding = binding.get_child_possessables()[0]
        self.add_float_track(comp_binding, "SensorWidth",  "Filmback.SensorWidth", file_data["sensor_width_mm"])
        self.add_float_track(comp_binding, "SensorHeight", "Filmback.SensorHeight", file_data["sensor_height_mm"])

    def add_binding_version_tag(self, binding):
        # type: (ue.MovieSceneBindingProxy) -> None
        """
        Tag the binding version to see clearly which version it is

        Args:
            binding: The actor bin ding to the level sequence
        """
        for tag in ue.MovieSceneBindingTagExtensions.get_binding_tags(binding):
            ue.MovieSceneBindingTagExtensions.untag_binding(binding, tag)

        version_num = self.data["version_num"]
        tag_text = f"Version:{version_num}"
        ue.MovieSceneBindingTagExtensions.tag_binding(binding, tag_text)

    def import_static_mesh(self, file_data):
        # type: (Any, dict, str) -> None
        """
        Import environment asset as a static mesh
        and add to the level

        Args:
            fbx_path: Path of the environment fbx file
        """
        # import the actor and its fbx path
        self.ftver.asset_version_id = file_data["ftrack_id"]
        asset_fbx_path = file_data["asset_fbx_path"]
        asset_name = file_data["namespace"]
        asset_importer = fbx_asset_import.FBXAssetImport(asset_fbx_path, self.ftver, False)
        asset_importer.import_asset()
        static_mesh = asset_importer.static_mesh
        ue.log_warning(f"Static mesh path: {static_mesh}")

        # add the static mesh to the map
        actor = api_wrap.spawn_actor_from_object(static_mesh)
        actor.set_actor_label(asset_name)

    def set_camera_settings(self):
        """
        set the focus settings on the camera method
        """
        if self.import_only:
            ue.log_warning("No camera to set")
            return
        ls = ue.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence()
        binding_and_actor = sequencer_utils.find_binding_by_actor_class(ue.CineCameraActor, ls)
        if not binding_and_actor:
            ue.log_warning("No camera actor or binding found")
            return

        camera_actor = binding_and_actor[1]
        comp = camera_actor.get_cine_camera_component()
        focus = comp.get_editor_property("focus_settings")
        focus.focus_method = ue.CameraFocusMethod.DISABLE

    def save_level_and_ls(self):
        """
        Save the level sequence and level
        """
        ue.EditorAssetLibrary.save_loaded_asset(self.ls)
        ue.EditorLoadingAndSavingUtils.save_current_level()
        ue.EditorAssetLibrary.sync_browser_to_objects([self.ls.get_full_name()])
