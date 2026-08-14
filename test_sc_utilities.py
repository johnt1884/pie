import os
import shutil
import tempfile
import unittest
import importlib.util

spec = importlib.util.spec_from_file_location("thumbnail_scanner", "thumbnail_scanner (2).py")
ts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ts)

class TestSCUtilities(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.old_cwd = os.getcwd()
        os.chdir(self.test_dir)

    def tearDown(self):
        os.chdir(self.old_cwd)
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_get_projects_and_find_videos_subfolders(self):
        # Top-level project
        proj_a = os.path.join(self.test_dir, "ProjectA")
        os.makedirs(proj_a, exist_ok=True)
        vid_a = os.path.join(proj_a, "videoA.mp4")
        with open(vid_a, "w") as f: f.write("dummy")

        # Nested project
        sub_proj = os.path.join(self.test_dir, "ProjectB", "SubCat")
        os.makedirs(sub_proj, exist_ok=True)
        vid_b = os.path.join(sub_proj, "videoB.mkv")
        with open(vid_b, "w") as f: f.write("dummy")

        # Ignored special folder inside ProjectB
        sc_dir = os.path.join(self.test_dir, "ProjectB", "sc")
        os.makedirs(sc_dir, exist_ok=True)

        projects = ts.get_projects(self.test_dir)
        expected_projects = [
            "ProjectA",
            "ProjectB",
            os.path.join("ProjectB", "SubCat")
        ]
        self.assertEqual(projects, expected_projects)

        vids_proj_b = ts.find_videos(os.path.join(self.test_dir, "ProjectB"))
        # ProjectB itself has no videos directly in it or in special dirs
        self.assertEqual(vids_proj_b, [])

        vids_sub = ts.find_videos(sub_proj)
        self.assertEqual(vids_sub, [os.path.abspath(vid_b)])

    def test_update_sc_data_subfolders(self):
        # Create ProjectA with sc/video1.lnk
        proj_a_sc = os.path.join(self.test_dir, "ProjectA", "sc")
        os.makedirs(proj_a_sc, exist_ok=True)
        with open(os.path.join(proj_a_sc, "video1.lnk"), "w") as f:
            f.write("dummy")

        # Create ProjectB/SubCategory/sc/video2.lnk
        sub_sc = os.path.join(self.test_dir, "ProjectB", "SubCategory", "sc")
        os.makedirs(sub_sc, exist_ok=True)
        with open(os.path.join(sub_sc, "video2.lnk"), "w") as f:
            f.write("dummy")

        # Run update_sc_data
        ts.update_sc_data(verbose=False)

        # Check scdata.txt created in ProjectA and ProjectB/SubCategory
        proj_a_scdata = os.path.join(self.test_dir, "ProjectA", "scdata.txt")
        sub_scdata = os.path.join(self.test_dir, "ProjectB", "SubCategory", "scdata.txt")
        root_scdata = os.path.join(self.test_dir, "scdata.txt")

        self.assertTrue(os.path.exists(proj_a_scdata))
        self.assertTrue(os.path.exists(sub_scdata))
        self.assertFalse(os.path.exists(root_scdata))

        with open(proj_a_scdata, "r") as f:
            content = f.read().splitlines()
            self.assertEqual(content, ["video1.lnk"])

        with open(sub_scdata, "r") as f:
            content = f.read().splitlines()
            self.assertEqual(content, ["video2.lnk"])

        # Remove video2.lnk and test cleanup of stale scdata.txt
        os.remove(os.path.join(sub_sc, "video2.lnk"))
        ts.update_sc_data(verbose=False)
        self.assertFalse(os.path.exists(sub_scdata))

    def test_update_selections_subfolders(self):
        # Top level project
        proj_a = os.path.join(self.test_dir, "ProjectA")
        os.makedirs(os.path.join(proj_a, "sc"), exist_ok=True)
        with open(os.path.join(proj_a, "sc", "file1.txt"), "w") as f:
            f.write("dummy")

        # Nested subfolder with Landscape
        sub_dir = os.path.join(self.test_dir, "ProjectB", "SubCat")
        os.makedirs(os.path.join(sub_dir, "Landscape"), exist_ok=True)
        with open(os.path.join(sub_dir, "Landscape", "land1.jpg"), "w") as f:
            f.write("dummy")

        ts.update_selections(verbose=False)

        proj_a_sel = os.path.join(proj_a, "selections.txt")
        sub_sel = os.path.join(sub_dir, "selections.txt")

        self.assertTrue(os.path.exists(proj_a_sel))
        self.assertTrue(os.path.exists(sub_sel))

        with open(proj_a_sel, "r") as f:
            text = f.read()
            self.assertIn("file1.txt", text)

        with open(sub_sel, "r") as f:
            text = f.read()
            self.assertIn("land1.jpg", text)

    def test_generate_sc_new_subfolders(self):
        sub_sc = os.path.join(self.test_dir, "ProjectB", "SubCat", "sc")
        os.makedirs(sub_sc, exist_ok=True)
        with open(os.path.join(sub_sc, "new1.lnk"), "w") as f:
            f.write("dummy")

        ts.generate_sc_new(verbose=False)

        scnew_file = os.path.join(self.test_dir, "ProjectB", "SubCat", "scnew.txt")
        self.assertTrue(os.path.exists(scnew_file))
        with open(scnew_file, "r") as f:
            self.assertEqual(f.read().splitlines(), ["new1.lnk"])

    def test_update_sc_date_subfolders(self):
        sub_sc = os.path.join(self.test_dir, "ProjectB", "SubCat", "sc")
        os.makedirs(sub_sc, exist_ok=True)
        lnk_path = os.path.join(sub_sc, "date1.lnk")
        with open(lnk_path, "w") as f:
            f.write("dummy")

        ts.update_sc_date(verbose=False)

        scdate_file = os.path.join(self.test_dir, "ProjectB", "SubCat", "scdate.txt")
        self.assertTrue(os.path.exists(scdate_file))

if __name__ == "__main__":
    unittest.main()
