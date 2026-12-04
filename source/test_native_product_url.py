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
