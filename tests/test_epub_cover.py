import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image, ImageDraw


class EpubCoverTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.book = self.root / 'book'
        self.book.mkdir()

    def pages(self, folder, count):
        folder.mkdir(exist_ok=True)
        for index in range(count):
            Image.new('L', (400, 600), index * 50).save(folder / f'{index}.png')

    def convert(self, *args, source=None):
        cli = Path(__file__).resolve().parents[1] / 'kcc-c2e.py'
        env = dict(os.environ, TMPDIR=str(self.root), TEMP=str(self.root), TMP=str(self.root))
        subprocess.run([sys.executable, str(cli), '-f', 'EPUB', *args, str(source or self.book)],
                       env=env, check=True)
        return sorted(self.root.glob('*.epub'))

    def checkPages(self, path, count):
        with ZipFile(path) as epub:
            self.assertIn('OEBPS/Images/cover.jpg', epub.namelist())
            opf = ElementTree.fromstring(epub.read('OEBPS/content.opf'))
            self.assertEqual(len(opf.findall('.//{*}itemref')), count)
            for file, tag, attr in [('nav.xhtml', 'a', 'href'), ('toc.ncx', 'content', 'src')]:
                tree = ElementTree.fromstring(epub.read('OEBPS/' + file))
                links = tree.findall('.//{*}' + tag)
                self.assertTrue(links)
                for link in links:
                    self.assertIn('OEBPS/' + link.get(attr), epub.namelist())

    @unittest.skipUnless(shutil.which('7zz' if sys.platform == 'darwin' else '7z'), 'requires 7-Zip')
    def test_processed_cbz(self):
        source = self.root / 'sample.cbz'
        with ZipFile(source, 'w') as archive:
            for index in range(3):
                page = self.book / f'{index}.png'
                image = Image.new('L', (400, 600), 255)
                ImageDraw.Draw(image).rectangle((10, 10, 390, 590), outline=index, width=5)
                image.save(page)
                archive.write(page, page.name)
        path, = self.convert('--skip-cover-page', source=source)
        self.checkPages(path, 2)
        with ZipFile(path) as epub:
            self.assertNotIn('OEBPS/Images/kcc-0001-kcc-x.jpg', epub.namelist())
            self.assertIn('OEBPS/Images/kcc-0002-kcc-x.jpg', epub.namelist())

    def test_default_keeps_first_page(self):
        self.pages(self.book, 3)
        self.checkPages(self.convert('-n')[0], 3)

    def test_automatic_cover_and_bookmarks(self):
        self.pages(self.book, 3)
        (self.book / 'ComicInfo.xml').write_text(
            '<ComicInfo><Pages><Page Image="0" Bookmark="Cover"/>'
            '<Page Image="2" Bookmark="Finale"/></Pages></ComicInfo>')
        path, = self.convert('-n', '--skip-cover-page')
        self.checkPages(path, 2)
        with ZipFile(path) as epub:
            self.assertNotIn('OEBPS/Images/kcc-0001.png', epub.namelist())
            self.assertIn(b'kcc-0003.xhtml', epub.read('OEBPS/nav.xhtml'))
        self.assertTrue((self.book / '0.png').exists())

    def test_only_page(self):
        self.pages(self.book, 1)
        self.checkPages(self.convert('-n', '--skip-cover-page')[0], 1)

    def test_custom_cover(self):
        self.pages(self.book, 3)
        self.pages(self.root / 'Covers', 1)
        self.checkPages(self.convert('-n', '--skip-cover-page')[0], 3)

    def test_split_volumes(self):
        self.pages(self.book / 'First', 3)
        self.pages(self.book / 'Second', 3)
        first, second = self.convert('-n', '--skip-cover-page', '--batchsplit', '2')
        self.checkPages(first, 2)
        self.checkPages(second, 3)
