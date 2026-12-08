import unittest
from native_ui import detected_product_url


class ProductUrlTests(unittest.TestCase):
    def test_account_urls_are_independent_and_html_query_is_normalized(self):
        first=detected_product_url({'opened':True,'url':'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=product_a&amp;pno=2'})
        second=detected_product_url({'opened':True,'url':'https://on-line.1kuji.com/Form/Product/SelectBoxDetail.aspx?pid=product_b&lbdid=0123456789ABCDEF'})
        self.assertEqual(first,'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=product_a&pno=2')
        self.assertEqual(second,'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=product_b&pno=1')

    def test_home_login_checkout_and_foreign_origin_are_rejected(self):
        for url in ('https://on-line.1kuji.com/','https://on-line.1kuji.com/Form/User/Login.aspx',
                    'https://on-line.1kuji.com/Form/Order/Confirm.aspx?pid=sample',
                    'https://example.com/Form/Product/SelectBox.aspx?pid=sample',
                    'https://on-line.1kuji.com/Form/Product/ProductDetail.aspx?pid=bad!'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                detected_product_url({'opened':True,'url':url})

    def test_closed_account_does_not_fall_back_to_saved_product(self):
        with self.assertRaises(ValueError):
            detected_product_url({'opened':False,'config':{'url':'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=old'}})


class FollowRemoteSettingsTests(unittest.TestCase):
    """T-037: the main window shows settings the phone console saved, unless the person is typing in its form."""
    def fake(self, stamp, focus):
        from unittest.mock import Mock
        ui = Mock(settings_seen=1, settings_stamp=Mock(return_value=stamp))
        ui.root.focus_get.return_value = focus
        return ui

    def test_reloads_only_when_the_file_changed_and_no_entry_has_focus(self):
        import tkinter as tk
        from unittest.mock import Mock
        from native_ui import NativeUI
        for stamp, focus, reloaded in ((1, None, False), (None, None, False), (2, None, True),
                                       (2, Mock(spec=tk.Entry), False)):
            with self.subTest(stamp=stamp, focus=focus):
                ui = self.fake(stamp, focus)
                NativeUI.follow_remote_settings(ui)
                self.assertEqual(ui.load_settings.called, reloaded)
