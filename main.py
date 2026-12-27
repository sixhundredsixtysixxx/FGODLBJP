import os
import requests
import time
import json
import fgourl
import user
import coloredlogs
import logging
import sys

userIds = os.environ["userIds"].split(",")
authKeys = os.environ["authKeys"].split(",")
secretKeys = os.environ["secretKeys"].split(",")
webhook_discord_url = os.environ["webhookDiscord"]
device_info = os.environ.get("DEVICE_INFO_SECRET")
appCheck = os.environ.get("APP_CHECK_SECRET")
user_agent_2 = os.environ.get("USER_AGENT_SECRET_2")
fate_region = "JP"

userNums = len(userIds)
authKeyNums = len(authKeys)
secretKeyNums = len(secretKeys)

logger = logging.getLogger("FGO Daily Login")
coloredlogs.install(fmt="%(asctime)s %(name)s %(levelname)s %(message)s")


_version_data = None


def _get_version_data():
    global _version_data
    if _version_data is not None:
        return _version_data
    endpoint = (
        "https://raw.githubusercontent.com/sixhundredsixtysixxx/FGO-JP-NA-VerCode-Extractor/refs/heads/master/jp.json"
    )
    last_error = None
    for attempt in range(3):
        response = None
        try:
            response = requests.get(endpoint, timeout=15)
            response.raise_for_status()
            _version_data = json.loads(response.text)
            return _version_data
        except Exception as ex:
            last_error = ex
            snippet = response.text[:200] if response is not None else ""
            logger.warning(
                f"Version fetch attempt {attempt + 1}/3 failed: {ex} "
                f"response starts: {snippet!r}"
            )
            if attempt < 2:
                time.sleep(5)
    raise RuntimeError(f"Could not fetch jp.json after 3 attempts: {last_error}")


def get_latest_verCode():
    return _get_version_data()["verCode"]


def get_latest_appver():
    return _get_version_data()["appVer"]


def main():
    if userNums == authKeyNums and userNums == secretKeyNums:
        fgourl.set_latest_assets()
        for i in range(userNums):
            try:
                instance = user.user(userIds[i], authKeys[i], secretKeys[i])
                time.sleep(1)
                instance.topLogin()
                time.sleep(2)
                instance.topHome()
                time.sleep(0.5)
                instance.lq001()
                time.sleep(0.5)
                instance.Present()
                time.sleep(0.5)
                instance.lq002()
                time.sleep(2)
                instance.buyBlueApple()
                time.sleep(1)
                instance.lq003()
                time.sleep(1)

                # if "--Free_Gacha" in sys.argv:
                # instance.Free_Gacha()

                instance.drawFP()
                time.sleep(1)
                # instance.LTO_Gacha()
                # instance.LTO_drawFP()

            except Exception as ex:
                logger.error(ex)


if __name__ == "__main__":
    main()
