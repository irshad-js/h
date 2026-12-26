import unittest
import json
from PIL import Image, ImageFilter, ImageOps
import qrcode
import zxingcpp
from qrcode.util import MODE_8BIT_BYTE, MODE_ALPHA_NUM, QRData
from generate import BASE, ROOT


class QRTests(unittest.TestCase):
    def test_production_payloads_and_transformations(self):
        data = json.loads((ROOT / 'registry.json').read_text(encoding='utf-8'))
        for key in data['routes']:
            if not key.isdecimal(): continue
            url = f'{BASE}/{key}/'
            qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, box_size=8, border=4)
            qr.add_data(url); qr.make(fit=True)
            self.assertEqual(qr.version, 4)
            self.assertEqual(len(qr.get_matrix()), 41)
            source = qr.make_image().convert('RGB')
            cases = [source, source.rotate(90), source.rotate(180), source.rotate(270),
                     ImageOps.invert(source), ImageOps.mirror(source),
                     source.filter(ImageFilter.GaussianBlur(.8)),
                     source.resize((164, 164), Image.Resampling.LANCZOS)]
            for index, img in enumerate(cases):
                with self.subTest(id=key, case=index):
                    result = zxingcpp.read_barcode(img)
                    self.assertIsNotNone(result)
                    self.assertEqual(result.text, url)

    def test_compact_payload_decodes(self):
        # Vinyan V 1.1 (019) prints this shorter form; Pages redirects /h/019 to /h/019/.
        parts = [(b'HTTPS://IRSHAD-JS.GITHUB.IO/', MODE_ALPHA_NUM), (b'h', MODE_8BIT_BYTE), (b'/019', MODE_ALPHA_NUM)]
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=4)
        for text, mode in parts: qr.add_data(QRData(text, mode=mode), optimize=0)
        qr.make(fit=True)
        self.assertEqual(qr.version, 2)
        self.assertEqual(zxingcpp.read_barcode(qr.make_image().convert('RGB')).text, 'HTTPS://IRSHAD-JS.GITHUB.IO/h/019')
