"""--metadatatitle 2 keeps a usable title when ComicInfo.xml has no Title."""
import os
import shutil
import tempfile
import unittest

from kindlecomicconverter import comic2ebook


def comicinfo(title=''):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<ComicInfo>\n'
            '  <Series>Space Cats</Series>\n  <Number>4</Number>\n'
            + (f'  <Title>{title}</Title>\n' if title else '') +
            '</ComicInfo>\n')


class MetadataTitleTest(unittest.TestCase):
    def setUp(self):
        self.workdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.workdir, True)
        self.source = os.path.join(self.workdir, 'MyComic')
        os.mkdir(self.source)

    def title(self, xml, *args):
        with open(os.path.join(self.workdir, 'ComicInfo.xml'), 'w', encoding='utf-8') as f:
            f.write(xml)
        comic2ebook.options = comic2ebook.makeParser().parse_args([*args, self.source])
        comic2ebook.getMetadata(self.workdir, self.source)
        return comic2ebook.options.title

    def test_title_only_uses_comicinfo_title(self):
        self.assertEqual(self.title(comicinfo('Lost in Orbit'), '--metadatatitle', '2'), 'Lost in Orbit')

    def test_title_only_without_comicinfo_title_keeps_default(self):
        self.assertEqual(self.title(comicinfo(), '--metadatatitle', '2'), 'Space Cats #004')

    def test_title_only_without_comicinfo_title_keeps_given_title(self):
        self.assertEqual(self.title(comicinfo(), '--metadatatitle', '2', '-t', 'My Title'), 'My Title')


if __name__ == '__main__':
    unittest.main()
