import unittest
import uiautomator2 as u2
from time import sleep
import os
import logging
import pdb

from kea2.keaUtils import precondition, prob, KeaTestRunner, Options
from kea2.u2Driver import U2Driver

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(funcName)s - %(message)s'
)
logger = logging.getLogger(__name__)

PACKAGE_NAME = "it.feio.android.omninotes.alpha"
DEVICE_SERIAL = "emulator-5554"

class OmniNotesModel(unittest.TestCase):

    def setUp(self):
        self.d = u2.connect(DEVICE_SERIAL)

    @prob(0.2)
    @precondition(
        lambda self: self.d(description="Navigate up").exists
    )
    def test_goBack(self):
        print("[Kea2 Model] Action: Navigate back")
        self.d(description="Navigate up").click()
        sleep(0.5)

    @prob(0.2)
    @precondition(
        lambda self: self.d(description="drawer closed").exists
    )
    def test_openDrawer(self):
        print("[Kea2 Model] Action: Open drawer")
        self.d(description="drawer closed").click()
        sleep(0.5)

    @precondition(
        lambda self: self.d(resourceId="it.feio.android.omninotes.alpha:id/search_src_text").exists
    )
    def test_rotation_bug_check(self):
        print("[Kea2 Model] Action: Checking Rotation Bug...")

        self.d.set_orientation("l")
        sleep(2)
        self.d.set_orientation("n")
        sleep(2)

        if not self.d(resourceId="it.feio.android.omninotes.alpha:id/search_src_text").exists():
            print("[Kea2 Model] FAIL: Search box disappeared!")
            raise AssertionError("Bug Found: Search box disappeared after rotation")
        else:
            print("[Kea2 Model] PASS: Search box persisted.")


class Feat4_Example1(unittest.TestCase):

    def setUp(self):
        logger.info("=" * 60)
        logger.info("setUp: Connect device and restart application")
        logger.info("=" * 60)
        self.d = u2.connect(DEVICE_SERIAL)
        self.d.set_orientation("n")
        self.d.app_stop(PACKAGE_NAME)
        self.d.app_start(PACKAGE_NAME)
        self.d.wait_activity("it.feio.android.omninotes.MainActivity", timeout=10)
        sleep(2)

    def debug_breakpoint(self, msg="Breakpoint triggered"):
        logger.warning(f"\n{'#' * 20} DEBUG: {msg} {'#' * 20}")
        logger.warning("-> Entering PDB. Type 'c' to continue, 'p variable' to print.")
        pdb.set_trace()

    def run_kea2_runner(self):
        logger.info(">>> [Hybrid Mode] Handing over control to KeaTestRunner <<<")

        KeaTestRunner.setOptions(
            Options(
                debug=False,
                driverName="d",
                Driver=U2Driver,
                packageNames=[PACKAGE_NAME],
                maxStep=15,
                serial=DEVICE_SERIAL
            )
        )

        suite = unittest.TestLoader().loadTestsFromTestCase(OmniNotesModel)
        runner = KeaTestRunner(verbosity=2)
        result = runner.run(suite)

        logger.info(f">>> [Hybrid Mode] Kea2 Finished. Result: {result} <<<")
        return result

    # Case 1: Create Note -> Add Tag
    def test_case1_add_tag_show_tags(self):
        logger.info("Starting Case 1: Add Tag")
        self.d(resourceId="it.feio.android.omninotes.alpha:id/fab_expand_menu_button").long_click()
        self.d(resourceId="it.feio.android.omninotes.alpha:id/detail_content").set_text("hello kea2! #hello")
        self.d(description="More options").click()

        if self.d(text="Disable checklist").exists():
            self.d(text="Disable checklist").click()
        else:
            self.d.press("back")

        if os.environ.get('KEA2_HYBRID_MODE', '').lower() == 'true':
            logger.info("Hybrid Mode: Handing over to Kea2...")
            self.run_kea2_runner()
            return

        logger.info("Manual Mode: Clicking Menu Tag")
        self.d(resourceId="it.feio.android.omninotes.alpha:id/menu_tag").click()

    # Case 2: Create Note -> Add Category
    def test_case2_add_category(self):
        logger.info("Starting Case 2: Add Category")
        self.d(resourceId="it.feio.android.omninotes.alpha:id/fab_expand_menu_button").long_click()
        sleep(1)
        self.d(resourceId="it.feio.android.omninotes.alpha:id/detail_content").set_text("Hello world")
        sleep(2)
        self.d(resourceId="it.feio.android.omninotes.alpha:id/menu_category").click()
        sleep(0.5)
        self.d(resourceId="it.feio.android.omninotes.alpha:id/md_buttonDefaultPositive").click()
        sleep(0.5)
        self.d(resourceId="it.feio.android.omninotes.alpha:id/category_title").set_text("aaa")
        self.d(resourceId="it.feio.android.omninotes.alpha:id/save").click()

        if os.environ.get('KEA2_HYBRID_MODE', '').lower() == 'true':
            logger.info("Hybrid Mode: Handing over to Kea2...")
            self.run_kea2_runner()
            return

        logger.info("Manual Mode: Category added (Step verification)")

    # Case 3: Create Note->Delete->Search (Verify Absence)
    def test_case3_delete_note_search(self):
        logger.info("Starting Case 3: Delete and Search")

        self.d(resourceId="it.feio.android.omninotes.alpha:id/fab_expand_menu_button").long_click()
        self.d(resourceId="it.feio.android.omninotes.alpha:id/detail_title").set_text("Hello112233")
        self.d(resourceId="it.feio.android.omninotes.alpha:id/detail_content").set_text("Hello world")
        self.d(description="drawer open").click()
        self.d(resourceId="it.feio.android.omninotes.alpha:id/note_title").long_click()
        self.d(description="More options").click()
        self.d(text="Trash").click()

        if os.environ.get('KEA2_HYBRID_MODE', '').lower() == 'true':
            logger.info("Hybrid Mode: Handing over to Kea2...")
            self.run_kea2_runner()
            return

        logger.info("Manual Mode: Searching for deleted note...")
        self.d(resourceId="it.feio.android.omninotes.alpha:id/menu_search").click()
        self.d(resourceId="it.feio.android.omninotes.alpha:id/search_src_text").set_text("Hello112233")
        self.d.press("enter")

    # Case 4: 搜索框功能测试
    def test_case4_extended_search(self):
        logger.info("Starting Extended Search Test")
        self.d.set_fastinput_ime(True)

        search_inputs = [
            "Normal Search Query",
            "Long English sentence limit test 1234567890",
            "!@#$%^&*()_+<>?:{}|",
            "SQL' Injection Test",
            "   Space Start End   "
        ]

        fab_id = "it.feio.android.omninotes.alpha:id/fab_expand_menu_button"
        title_id = "it.feio.android.omninotes.alpha:id/detail_title"
        content_id = "it.feio.android.omninotes.alpha:id/detail_content"
        search_menu_id = "it.feio.android.omninotes.alpha:id/menu_search"
        search_box_id = "it.feio.android.omninotes.alpha:id/search_src_text"

        for idx, text in enumerate(search_inputs):
            logger.info(f"\n--- Round {idx + 1}: Testing with input '{text}' ---")

            logger.info("1. Creating Note...")
            if not self.d(resourceId=fab_id).exists():
                logger.warning("FAB not found, trying to return to main screen...")
                self.d.press("back")
                sleep(1)

            self.d(resourceId=fab_id).long_click()

            if not self.d(resourceId=title_id).wait(timeout=5.0):
                logger.error("Failed to open note editor!")
                continue

            self.d(resourceId=title_id).set_text(f"Test_{idx}")
            self.d(resourceId=content_id).set_text(text)
            self.d.press("back")
            sleep(1)

            if os.environ.get('KEA2_HYBRID_MODE', '').lower() == 'true':
                logger.info("Note created. Hybrid Mode matches. Running Kea2 Runner...")
                self.run_kea2_runner()
                self.d.set_fastinput_ime(False)
                return

            logger.info("2. Searching Note (Manual)...")
            if self.d(resourceId=search_menu_id).exists():
                self.d(resourceId=search_menu_id).click()

            self.d(resourceId=search_box_id).set_text(text)
            sleep(0.5)
            self.d.press("enter")
            sleep(2)

            logger.info("3. Resetting to main list...")
            max_retries = 5
            for i in range(max_retries):
                if self.d(resourceId=fab_id).exists():
                    break
                self.d.press("back")
                sleep(1)
            sleep(1)

        self.d.set_fastinput_ime(False)
        logger.info("Extended search test finished.")

    # Case 5:旋转Bug测试
    def test_case5_rotation_persistence(self):
        '''
        [Case 5] 手动打开搜索框 -> 验证旋转 Bug
        '''
        logger.info("Starting Case 5 (Rotation Bug Reproduction)...")

        search_menu_id = "it.feio.android.omninotes.alpha:id/menu_search"
        search_box_id = "it.feio.android.omninotes.alpha:id/search_src_text"

        if self.d(resourceId=search_menu_id).exists():
            logger.info("Manual: Clicking search icon...")
            self.d(resourceId=search_menu_id).click()
            sleep(1)

        if not self.d(resourceId=search_box_id).exists():
            logger.error("Precondition Failed: Search box not open.")
            return
        logger.info("Precondition satisfied. Search box is open.")

        if os.environ.get('KEA2_HYBRID_MODE', '').lower() == 'true':
            logger.info("Environment matches. Handing over to Kea2 Runner...")
            self.run_kea2_runner()
            return

        logger.info("Manual Mode: Rotating device...")
        self.d.set_orientation("l")
        sleep(2)
        self.d.set_orientation("n")
        sleep(2)

        if not self.d(resourceId=search_box_id).exists():
            raise AssertionError("Manual Check Failed: Search box lost!")

    def tearDown(self):
        logger.info("tearDown: Cleanup work")
        self.d.set_orientation("n")


def main():
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(Feat4_Example1))
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)


if __name__ == "__main__":
    main()