"""ComicInfo.xml with empty elements is still read and written (empty <Summary/> etc.)."""
import os
import shutil
import tempfile
import unittest
from xml.dom.minidom import parse

from kindlecomicconverter.metadata import MetadataParser


COMICINFO = """<?xml version="1.0" encoding="utf-8"?>
<ComicInfo>
  <Series>Space Cats</Series>
  <Volume></Volume>
  <Number>4</Number>
  <Summary/>
  <Writer>Ann Lee</Writer>
  <Inker></Inker>
</ComicInfo>
"""


class EmptyElementsTest(unittest.TestCase):
    def setUp(self):
        self.workdir = tempfile.mkdtemp()
        self.path = os.path.join(self.workdir, 'ComicInfo.xml')
        with open(self.path, 'w', encoding='utf-8') as f:
            f.write(COMICINFO)

    def tearDown(self):
        shutil.rmtree(self.workdir, True)

    def test_empty_elements_do_not_hide_other_fields(self):
        data = MetadataParser(self.path).data
        self.assertEqual(data['Series'], 'Space Cats')
        self.assertEqual(data['Number'], '4')
        self.assertEqual(data['Volume'], '')
        self.assertEqual(data['Summary'], '')
        self.assertEqual(data['Writers'], ['Ann Lee'])
        self.assertEqual(data['Inkers'], [])

    def test_save_fills_empty_elements(self):
        parser = MetadataParser(self.path)
        parser.data['Summary'] = 'Cats in space.'
        parser.data['Inkers'] = ['Bo Kim']
        parser.saveXML()
        doc = parse(self.path)
        self.assertEqual(doc.getElementsByTagName('Summary')[0].firstChild.nodeValue, 'Cats in space.')
        self.assertEqual(doc.getElementsByTagName('Inker')[0].firstChild.nodeValue, 'Bo Kim')
        self.assertEqual(MetadataParser(self.path).data['Series'], 'Space Cats')


if __name__ == '__main__':
    unittest.main()
