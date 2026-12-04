import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from plain_chrome import connect_account_chrome


class PlainChromeTests(unittest.IsolatedAsyncioTestCase):
    async def connect_fixture(self, runtime, actual_profile):
        original = SimpleNamespace(url='https://on-line.1kuji.com/Form/Product/SelectBoxDetail.aspx?pid=sample')
        probe = SimpleNamespace(goto=AsyncMock(), close=AsyncMock(),
                                locator=MagicMock(return_value=SimpleNamespace(inner_text=AsyncMock(return_value=str(actual_profile)))))
        context = SimpleNamespace(new_page=AsyncMock(return_value=probe), pages=[original])
        browser = SimpleNamespace(contexts=[context])
        playwright = SimpleNamespace(chromium=SimpleNamespace(connect_over_cdp=AsyncMock(return_value=browser)))
        with patch('plain_chrome.socket.socket') as socket_factory, patch('plain_chrome.subprocess.Popen') as launch:
            socket_factory.return_value.__enter__.return_value.connect_ex.return_value = 0
            result = await connect_account_chrome(playwright, runtime, 'A')
            launch.assert_not_called()
        return result, original, probe

    async def test_reconnect_keeps_existing_queue_page(self):
        with tempfile.TemporaryDirectory() as runtime:
            result, original, probe = await self.connect_fixture(runtime, Path(runtime) / 'profiles-plain-chrome/A/Default')
            self.assertIs(result[2], original)
            probe.close.assert_awaited_once()

    async def test_wrong_profile_is_rejected(self):
        with tempfile.TemporaryDirectory() as runtime:
            with self.assertRaisesRegex(ValueError, '其他 Chrome'):
                await self.connect_fixture(runtime, Path(runtime) / 'unrelated/Default')

    async def test_invalid_account_is_rejected_before_launch(self):
        with self.assertRaises(ValueError):
            await connect_account_chrome(None, '.', '../A')
