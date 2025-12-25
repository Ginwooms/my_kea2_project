import unittest
import uiautomator2 as u2
from time import sleep
import os
import logging
import pdb
import random
import adbutils

# 引入官方库
from kea2 import KeaTestRunner, Options, U2Driver
from kea2.keaUtils import precondition, prob, JsonResult

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(funcName)s - %(message)s'
)
logger = logging.getLogger(__name__)

PACKAGE_NAME = "it.feio.android.omninotes.alpha"
DEVICE_SERIAL = "emulator-5554"
TARGET_ID = "it.feio.android.omninotes.alpha:id/fab_expand_menu_button"


# 环境清理
def force_reset_uiautomator():
    logger.info(">>> [INIT] 正在清理后台 Uiautomator 服务...")
    try:
        device = adbutils.adb.device(DEVICE_SERIAL)
        device.shell("am force-stop com.github.uiautomator")
        device.shell("am force-stop com.github.uiautomator.test")
        sleep(1)
        logger.info(">>> [INIT] 清理完成。")
    except Exception as e:
        logger.warning(f">>> [INIT] 清理失败 (非致命): {e}")


# 1. 核心逻辑
def apply_core_logic_patch():
    logger.info(">>> [PATCH] 正在修改核心逻辑...")
    def mocked_random():
        print(f"\n{'=' * 50}", flush=True)
        print(f"[CORE_MOD] 捕获到Kea2的概率计算请求！", flush=True)
        print(f"[CORE_MOD] 现逻辑: 强制返回-1.0，确保用例被执行", flush=True)
        print(f"{'=' * 50}\n", flush=True)

        print(">>> 正在进入断点，请截图控制台输出... (输入 'c' 继续)")
        pdb.set_trace()
        return -1.0

    random.random = mocked_random

    def patched_run(self, test):
        logger.info(">>> [PATCHED_RUN] 使用纯 Python 逻辑执行 Kea2 调度...")

        self.allProperties = dict()
        self.collectAllProperties(test)
        self.resultclass = JsonResult
        JsonResult.setProperties(self.allProperties)

        result = self._makeResult()

        self.scriptDriver = u2.connect(DEVICE_SERIAL)

        max_steps = 2
        for step in range(max_steps):
            logger.info(f"--- Step {step + 1}/{max_steps} ---")
            try:
                xml_raw = self.scriptDriver.dump_hierarchy()
            except Exception as e:
                logger.error(f"Dump hierarchy failed: {e}")
                break

            if TARGET_ID in xml_raw:
                logger.info(f"[DEBUG] 目标控件已在 XML 中找到。")
            propsSatisfiedPrecond = self.getValidProperties(xml_raw, result)

            if not propsSatisfiedPrecond:
                logger.info("当前页面没有满足前置条件的测试用例。")
                continue

            logger.info(f"[DEBUG] 满足前置条件的用例数: {len(propsSatisfiedPrecond)}")

            # 概率过滤
            p = random.random()
            propsNameFilteredByP = []
            for propName, test_case in propsSatisfiedPrecond.items():
                if getattr(test_case, "prob", 1) >= p:
                    propsNameFilteredByP.append(propName)

            if not propsNameFilteredByP:
                continue
            # 执行测试
            execPropName = random.choice(propsNameFilteredByP)
            target_test = propsSatisfiedPrecond[execPropName]
            logger.info(f"执行选中的性质: {execPropName}")

            setattr(target_test, self.options.driverName, self.scriptDriver)
            try:
                result.addExcuted(target_test, step)
                target_test(result)
            except Exception as e:
                logger.error(f"执行出错 (预期内): {e}")

        logger.info(">>> [PATCHED_RUN] 执行结束")
        return result

    KeaTestRunner.run = patched_run
    logger.info(">>> [PATCH] 注入完成！")

# AI 模型定义

class OmniNotesModel(unittest.TestCase):
    def setUp(self):
        self.d = u2.connect(DEVICE_SERIAL)

    @prob(0.00001)
    @precondition(lambda self: self.d(resourceId=TARGET_ID).exists)
    def test_low_prob_search(self):
        print(f"\n{'!' * 50}")
        print("[Kea2 Model] 成功执行了 @prob(0.00001) 的低概率用例！")
        print("[Kea2 Model] 证明核心逻辑修改（忽略概率过滤）已生效。")
        print(f"{'!' * 50}\n")

        self.d(resourceId=TARGET_ID).click()
        sleep(1)
        self.d.press("back")

#业务测试类

class Feat4_Verification(unittest.TestCase):

    def setUp(self):
        force_reset_uiautomator()
        self.d = u2.connect(DEVICE_SERIAL)
        self.d.app_start(PACKAGE_NAME)
        self.d.set_orientation("n")
        logger.info("正在等待应用启动 (8s)...")
        sleep(8)

    def run_kea2_runner(self):
        apply_core_logic_patch()

        KeaTestRunner.setOptions(
            Options(
                debug=False,
                driverName="d",
                Driver=U2Driver,
                packageNames=[PACKAGE_NAME],
                maxStep=2,
                serial=DEVICE_SERIAL
            )
        )

        suite = unittest.TestLoader().loadTestsFromTestCase(OmniNotesModel)
        runner = KeaTestRunner(verbosity=2)
        runner.run(suite)

    def test_case_verification(self):
        logger.info("Starting Verification Case...")

        if self.d(resourceId=TARGET_ID).exists():
            logger.info("主界面检测通过，启动 Runner...")
            self.run_kea2_runner()
        else:
            logger.warning("未检测到主界面 FAB，尝试最后一次重启...")
            self.d.app_stop(PACKAGE_NAME)
            self.d.app_start(PACKAGE_NAME)
            sleep(8)
            if self.d(resourceId=TARGET_ID).exists():
                self.run_kea2_runner()
            else:
                logger.error(f"严重错误：找不到 ID {TARGET_ID}。")

    def tearDown(self):
        pass


def main():
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(Feat4_Verification))
    unittest.TextTestRunner(verbosity=2).run(suite)


if __name__ == "__main__":
    main()