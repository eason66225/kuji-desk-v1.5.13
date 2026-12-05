import unittest
from probe_box_api import script_candidates


class BoxApiDiscoveryTests(unittest.TestCase):
    def test_extracts_paths_without_query_values_or_user_data(self):
        source = '''const userId="private-user";
        fetch("/Form/Product/SelectBox.aspx/GetBoxes?userId=private-user");'''
        rows = script_candidates(source, 'https://on-line.1kuji.com/Js/list.js?v=2')
        self.assertEqual(rows[0]['path'], '/Form/Product/SelectBox.aspx/GetBoxes')
        self.assertEqual(rows[0]['line'], 2)
        self.assertNotIn('private-user', str(rows))
        self.assertFalse(rows[0]['verifiedAsBoxList'])

    def test_marks_mutating_endpoints_and_does_not_mislabel_html(self):
        source = '''fetch("/Form/Product/SelectBox.aspx");
        fetch("/Form/Product/SelectBoxDetail.aspx/GetLotteryBoxWaitCountWithInsertQueue");
        fetch("/Form/Product/SelectBoxDetail.aspx/DeleteWaitingLotteryBox");'''
        rows = script_candidates(source, 'https://on-line.1kuji.com/Js/site.js')
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row['mayMutate'] for row in rows))

    def test_foreign_origin_scripts_are_out_of_scope(self):
        self.assertEqual(script_candidates('fetch("/api/boxes")', 'https://example.com/list.js'), [])
